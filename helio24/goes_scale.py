"""Training labels harmonized across the GOES-16 XRS-B scaling cutover (config/goes-scale-harmonization-v1.json).

Before the cutover the SWPC operational XRS-B fluxes, and so the flare classes of the edited event lists, carry the
scaling factor 0.7; a scaled class C7.0 to C9.9 is a true peak flux of at least 1.0e-5 W m-2. These helpers plan the
bounded event-list download, parse the XRA rows, attribute them to HARPs through JSOC NOAA_ARS and turn training-role
windows positive. Nothing here reads a calibration or evaluation label.
"""
import re

import numpy as np
import pandas as pd

URL = 'https://www.ngdc.noaa.gov/stp/space-weather/swpc-products/daily_reports/solar_event_reports/{date:%Y/%m/%Y%m%d}events.txt'
LAST_ALLOWED_YEAR = 2019
RESERVED_START = pd.Timestamp('2024-01-01', tz='UTC')
OUTCOMES = ['attributed', 'ambiguous', 'unmapped', 'no_region', 'no_peak', 'after_cutover']
TIME = re.compile(r'(?:[ABU]?\d{4}|////)')
CLASS = re.compile(r'([ABCMX])(\d+)\.(\d)')
FLUX = re.compile(r'\d+(?:\.\d+)?E[-+]\d+')
REGION = re.compile(r'\d{4}')
OBSERVATORY = re.compile(r'G(\d{1,2})')


def event_list_dates(start, last, cutover):
    """Every file date from `start` to `last`, refusing any date on or after the cutover, in 2020 or later, or reserved."""
    naive = [pd.Timestamp(v).tz_localize(None) if pd.Timestamp(v).tz is not None else pd.Timestamp(v) for v in (start, last, cutover)]
    start, last, cutover = naive
    if last >= cutover:
        raise ValueError('An event list dated on or after the cutover is not allowed')
    if last.year > LAST_ALLOWED_YEAR or start > last:
        raise ValueError('Only event lists dated before 2020 are allowed')
    dates = pd.date_range(start, last, freq='D')
    if any(date.year in (2024, 2025) for date in dates):
        raise ValueError('Reserved period')
    return list(dates)


def event_list_url(date):
    date = pd.Timestamp(date)
    if date.year > LAST_ALLOWED_YEAR:
        raise ValueError('Only event lists dated before 2020 are allowed')
    return URL.format(date=date)


def _hhmm(value):
    if value == '////':
        return None
    digits = value[-4:]
    hours, minutes = int(digits[:2]), int(digits[2:])
    if hours > 23 or minutes > 59:
        raise ValueError(f'Invalid NOAA time {value}')
    return hours*60+minutes


def parse_xra(text, date):
    """XRA rows of one SWPC edited event list. Any XRA row that does not parse strictly stops the run (fail closed)."""
    date = pd.Timestamp(date)
    if f':Date: {date:%Y %m %d}' not in text:
        raise ValueError(f'NOAA event report date mismatch: {date:%Y-%m-%d}')
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith(('#', ':')):
            continue
        tokens = line.split()
        if 'XRA' not in tokens:
            continue
        at = tokens.index('XRA')
        before, after = tokens[:at], tokens[at+1:]
        if len(before) == 7 and before[1] == '+':
            before = [before[0], *before[2:]]
        if len(before) != 6 or not before[0].isdigit() or not all(TIME.fullmatch(v) for v in before[1:4]):
            raise ValueError(f'Unexpected XRA row {number} on {date:%Y-%m-%d}')
        begin, maximum, end, observatory = before[1], before[2], before[3], before[4]
        if len(after) < 2 or after[0] != '1-8A' or not CLASS.fullmatch(after[1]):
            raise ValueError(f'Unexpected XRA particulars at row {number} on {date:%Y-%m-%d}')
        region = None
        for token in after[2:]:
            if REGION.fullmatch(token) and region is None:
                region = 10000+int(token)
            elif not FLUX.fullmatch(token):
                raise ValueError(f'Unexpected XRA field {token!r} at row {number} on {date:%Y-%m-%d}')
        match = OBSERVATORY.fullmatch(observatory)
        if not match:
            raise ValueError(f'Unexpected XRA observatory {observatory!r} on {date:%Y-%m-%d}')
        letter, whole, tenth = CLASS.fullmatch(after[1]).groups()
        peak_minutes, begin_minutes = _hhmm(maximum), _hhmm(begin)
        peak = None
        if peak_minutes is not None:
            peak = pd.Timestamp(date.date(), tz='UTC')+pd.Timedelta(minutes=peak_minutes)
            if begin_minutes is not None and peak_minutes < begin_minutes:
                peak += pd.Timedelta(days=1)
        rows.append(dict(file_date=date.date(), event_number=int(before[0]), begin=begin, maximum=maximum, end=end,
                         observatory=observatory, goes_number=int(match.group(1)), goes_class=after[1], letter=letter,
                         class_tenths=int(whole)*10+int(tenth), noaa=region, peak_time=peak, line_number=number))
    return rows


def check_observatories(events, last_scaled_goes):
    """Every XRA row before the cutover must come from a scaled satellite (GOES 8 to 15), or the cutover is wrong."""
    if len(events) and (events.goes_number > last_scaled_goes).any():
        raise ValueError('An XRA row from GOES-16 or later appears before the cutover')


def harmonizing_events(events, low_tenths, high_tenths):
    """Scaled class C7.0 to C9.9: scaled peak flux 7.0e-6 to below 1.0e-5, true flux 1.0e-5 to below 1.43e-5."""
    chosen = events[events.letter.eq('C') & events.class_tenths.between(low_tenths, high_tenths)]
    return chosen.drop_duplicates(['peak_time', 'goes_class', 'noaa']).reset_index(drop=True)


def attribute(events, mapping, cutover):
    """One outcome per event: attributed to one HARP, ambiguous, unmapped, without region, without peak, or after cutover.

    The HARP comes from JSOC NOAA_ARS on the UTC date of the peak, as in config/relabel-v1.json. Only attributed events
    change labels; the others change nothing and are counted.
    """
    by_key = {(d, n): sorted(set(g.harp.astype(int))) for (d, n), g in mapping.groupby(['date', 'noaa'])}
    out = events.copy()
    outcomes, harps = [], []
    for row in out.itertuples():
        found = []
        if row.peak_time is None or pd.isna(row.peak_time):
            outcome = 'no_peak'
        elif row.peak_time >= cutover:
            outcome = 'after_cutover'
        elif row.noaa is None or pd.isna(row.noaa):
            outcome = 'no_region'
        else:
            found = by_key.get((row.peak_time.date(), int(row.noaa)), [])
            outcome = 'attributed' if len(found) == 1 else 'ambiguous' if found else 'unmapped'
        outcomes.append(outcome)
        harps.append(';'.join(map(str, found)))
    out['outcome'], out['harps'] = outcomes, harps
    return out


def harmonized_target(train, attributed, cutover):
    """(target, turned): a negative training window turns positive when an attributed event of its HARP peaks in
    [forecast_time, prediction_end) and the window's prediction_end is at or before the cutover. Positives stay."""
    if 'role' in train.columns and not train.role.eq('train').all():
        raise ValueError('Harmonized labels are computed inside the training role only')
    if not train.target.isin([0, 1]).all():
        raise ValueError('Binary training labels required')
    if attributed.outcome.ne('attributed').any() or (attributed.peak_time >= cutover).any():
        raise ValueError('Only attributed events peaking before the cutover may change a label')
    if train.prediction_end.max() >= RESERVED_START:
        raise ValueError('Reserved period')
    starts = pd.DatetimeIndex(train.forecast_time).as_unit('ns').asi8
    ends = pd.DatetimeIndex(train.prediction_end).as_unit('ns').asi8
    harp = train.harp.to_numpy()
    eligible = train.target.eq(0).to_numpy() & (ends <= pd.Timestamp(cutover).as_unit('ns').value)
    inside = np.zeros(len(train), dtype=bool)
    for h, group in attributed.groupby(attributed.harps.astype(int)):
        rows = np.flatnonzero(harp == h)
        if not len(rows):
            continue
        peaks = np.sort(pd.DatetimeIndex(pd.to_datetime(group.peak_time, utc=True)).as_unit('ns').asi8)
        left = np.searchsorted(peaks, starts[rows], side='left')
        right = np.searchsorted(peaks, ends[rows], side='left')
        inside[rows] = right > left
    turned = eligible & inside
    return np.where(turned, 1, train.target.to_numpy()).astype(np.int8), turned
