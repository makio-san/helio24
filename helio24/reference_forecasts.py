"""Zero-fit operational reference forecasts for HARP windows (config/reference-forecasts-v1.json).

Two references are scored on stored evaluation windows without any model fit:

- ``persistence_sgas``: alert when the most recent NOAA SGAS issued at least 30 minutes before the forecast time lists an
  M or X event of a NOAA region that JSOC NOAA_ARS maps to the HARP on the forecast date.
- ``mcintosh_poisson``: P = 1 - exp(-rate), the rate being the sum over the HARP's regions in the most recent issued SRS of
  the 24-hour M/X rate of their McIntosh class, counted from SRS listings and SGAS events of the years before the
  evaluation year only. A HARP with no region in that SRS gets the rate of such windows over the same prior years.

Every function here reads issue times and never a label of the evaluation year; the runner hides those before calling.
"""
import numpy as np
import pandas as pd

SAFETY = pd.Timedelta('30min')
MAX_AGE = pd.Timedelta('27h30min')
MX_LOGFLUX = -5.0
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
KEY = ['harp', 'forecast_time']
ZURICH = set('ABCDEFH')
PENUMBRA = set('xrsahk')
COMPACT = set('xoic')


def _ns(values):
    """UTC instants as naive datetime64[ns] (NaT kept)."""
    return pd.to_datetime(pd.Series(values), utc=True).dt.tz_localize(None).to_numpy(dtype='datetime64[ns]')


def assert_before_reserved(values):
    times = pd.to_datetime(pd.Series(values), utc=True).dropna()
    if len(times) and times.max() >= RESERVED_START:
        raise ValueError('Timestamp in the reserved 2024-2025 period')


def latest_product(issued, times, safety=SAFETY, max_age=MAX_AGE):
    """Issue time of the latest product issued at or before t - safety and at most max_age before t; NaT otherwise.

    A missing day is never filled by an older product: when the latest usable product is older than max_age the window
    has no product.
    """
    order = np.unique(_ns(pd.Series(issued).dropna()))
    t = _ns(times)
    index = np.searchsorted(order, t-safety.to_timedelta64(), side='right')-1
    found = index >= 0
    chosen = order[np.maximum(index, 0)] if len(order) else np.full(len(t), np.datetime64('NaT', 'ns'))
    fresh = found & ((t-chosen) <= max_age.to_timedelta64())
    return pd.Series(np.where(fresh, chosen, np.datetime64('NaT', 'ns'))).dt.tz_localize('UTC')


def _pairs(keys, mapping, used):
    """One row per window and NOAA number mapped to its HARP on the forecast date, with the product issue time used."""
    base = keys[KEY].reset_index(drop=True).copy()
    base['forecast_time'] = pd.to_datetime(base.forecast_time, utc=True)
    base['date'] = base.forecast_time.dt.date
    base['used'] = used.reset_index(drop=True)
    pairs = base.reset_index().merge(mapping[['harp', 'date', 'noaa']], on=['harp', 'date'], how='inner')
    return base, pairs


def persistence(keys, mapping, products, events):
    """Binary SGAS persistence per window: issued flag and alarm (M/X event of a mapped region in the latest SGAS)."""
    used = latest_product(products.issued_utc, keys.forecast_time)
    base, pairs = _pairs(keys, mapping, used)
    major = events[events.logflux.ge(MX_LOGFLUX) & events.noaa.notna()]
    flagged = set(zip(_ns(major.issued_utc), major.noaa.astype(int)))
    hit = np.array([(u, int(n)) in flagged for u, n in zip(_ns(pairs.used), pairs.noaa)], dtype=bool)
    alarm = np.zeros(len(base), dtype=bool)
    alarm[pairs['index'].to_numpy()[hit]] = True
    issued = base.used.notna().to_numpy()
    if (alarm & ~issued).any():
        raise RuntimeError('Persistence alarm without an issued SGAS')
    return pd.DataFrame({'persistence_issued': issued, 'persistence_sgas': alarm.astype(float)}, index=keys.index)


def check_mcintosh(rows):
    """Stop on a McIntosh class outside the modified Zurich, penumbra and compactness vocabularies."""
    z = rows.z.astype(str)
    bad = z[(z.str.len() != 3) | ~z.str[0].isin(ZURICH) | ~z.str[1].isin(PENUMBRA) | ~z.str[2].isin(COMPACT)]
    if len(bad):
        raise ValueError(f'Unknown McIntosh class: {sorted(set(bad))[:5]}')


def srs_match(keys, mapping, srs_issued, srs_rows):
    """Per window: the SRS issue time used and the long list of matched (window index, McIntosh class) rows."""
    used = latest_product(srs_issued.issued_utc, keys.forecast_time)
    base, pairs = _pairs(keys, mapping, used)
    rows = srs_rows[['issued_utc', 'noaa', 'z']].copy()
    rows['used_ns'] = _ns(rows.issued_utc)
    pairs = pairs.assign(used_ns=_ns(pairs.used))
    matched = pairs.dropna(subset=['used']).merge(rows[['used_ns', 'noaa', 'z']], on=['used_ns', 'noaa'], how='inner')
    status = pd.DataFrame({'srs_issued': base.used.notna().to_numpy()}, index=keys.index)
    status['srs_matched'] = np.isin(np.arange(len(base)), matched['index'].to_numpy())
    return status, matched[['index', 'noaa', 'z']].rename(columns={'index': 'position'})


def rate_table(srs_rows, products, events, year, first_day='2010-05-01'):
    """Per McIntosh class: SRS listings, M/X events of the listed region on the issue day, and the 24-hour rate.

    Only listings issued from first_day to 30 December of year - 1 count, and only when the SGAS that reports that day
    was issued before 1 January of the year; a listing whose day has no SGAS is dropped, never counted as quiet. The
    event day of an SGAS row is the UTC day before the SGAS issue date. Nothing of the year itself or later is read.
    """
    start = pd.Timestamp(first_day, tz='UTC')
    year_start = pd.Timestamp(f'{year}-01-01', tz='UTC')
    last_day = (year_start-pd.Timedelta(days=2)).date()
    products = products[products.issued_utc.lt(year_start)]
    report_day = (products.issued_utc.dt.normalize()-pd.Timedelta(days=1)).dt.date
    covered = set(report_day)
    listings = srs_rows[srs_rows.issued_utc.ge(start) & srs_rows.issued_utc.lt(year_start)].copy()
    listings['day'] = listings.issued_utc.dt.date
    listings = listings[listings.day.le(last_day)]
    dropped = int((~listings.day.isin(covered)).sum())
    listings = listings[listings.day.isin(covered)]
    major = events[events.issued_utc.lt(year_start) & events.logflux.ge(MX_LOGFLUX) & events.noaa.notna()].copy()
    major['day'] = (major.issued_utc.dt.normalize()-pd.Timedelta(days=1)).dt.date
    major = major.drop_duplicates(['day', 'noaa', 'event_time', 'logflux'])
    counts = major.groupby(['day', 'noaa']).size().rename('events').reset_index()
    counts['noaa'] = counts.noaa.astype(int)
    listings = listings.merge(counts, on=['day', 'noaa'], how='left').fillna({'events': 0})
    table = listings.groupby('z').agg(listings=('noaa', 'size'), events=('events', 'sum')).reset_index()
    table['events'] = table.events.astype(int)
    table['rate'] = table.events/table.listings
    pooled = float(table.events.sum()/table.listings.sum()) if len(table) else float('nan')
    summary = dict(year=year, listings=int(table.listings.sum()), events=int(table.events.sum()), pooled_rate=pooled,
                   listings_without_sgas_day=dropped, classes=int(len(table)),
                   first_listing_day=str(listings.day.min()) if len(listings) else None,
                   last_listing_day=str(listings.day.max()) if len(listings) else None)
    return table.sort_values('z').reset_index(drop=True), summary


def unmapped_rate(windows, status, year):
    """Positive share q of prior-year windows with an issued SRS but no matched region, as the rate -ln(1 - q).

    Only windows whose prediction interval ends at or before 1 January of the year are used.
    """
    use = (pd.to_datetime(windows.prediction_end, utc=True).le(pd.Timestamp(f'{year}-01-01', tz='UTC')).to_numpy()
           & status.srs_issued.to_numpy() & ~status.srs_matched.to_numpy())
    if not use.any():
        raise ValueError(f'No prior-year window without a matched SRS region: {year}')
    share = float(windows.target.to_numpy()[use].mean())
    if share >= 1:
        raise ValueError('Unmapped positive share of one gives no finite rate')
    return dict(year=year, windows=int(use.sum()), positives=int(windows.target.to_numpy()[use].sum()), share=share,
                rate=float(-np.log1p(-share)))


def mcintosh_probability(status, matched, table, pooled, unmapped):
    """P = 1 - exp(-sum of class rates of the matched regions); unmapped rate when issued with no match; NaN when not issued.

    A class absent from the rate table gets the pooled rate of all listings.
    """
    rates = dict(zip(table.z, table.rate))
    per_row = matched.z.map(rates).fillna(pooled).to_numpy(dtype=float)
    total = np.zeros(len(status))
    np.add.at(total, matched.position.to_numpy(dtype=int), per_row)
    issued = status.srs_issued.to_numpy()
    rate = np.where(status.srs_matched.to_numpy(), total, unmapped)
    probability = np.where(issued, -np.expm1(-rate), np.nan)
    unseen = int((~matched.z.isin(rates)).sum())
    return pd.Series(probability, index=status.index), unseen


def beats(winner, loser):
    """Alert precision higher (an arm without alert windows has no precision and loses) and not more missed positive runs."""
    pw, pl = winner['precision'], loser['precision']
    higher = pd.notna(pw) and (pd.isna(pl) or pw > pl)
    return bool(higher and winner['missed_positive_runs'] <= loser['missed_positive_runs'])


def drops(rows, cycle24, cycle25):
    """Alert precision in every cycle-25 year below the lowest cycle-24 precision (no precision counts as below)."""
    early = [rows[y]['precision'] for y in cycle24 if pd.notna(rows[y]['precision'])]
    if not early:
        return False
    floor = min(early)
    return bool(all(pd.isna(rows[y]['precision']) or rows[y]['precision'] < floor for y in cycle25))
