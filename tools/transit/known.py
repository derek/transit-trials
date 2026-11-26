"""Is this signal already known? TOI, CTOI and NASA SPOC TCE cross-match.

Periodic signals: match at every period ratio n/m with n, m <= 10 (tools/gates.period_match), because
the search often locks on to 2-5x or 1/2-1/5 of the true period. Single dips: is the star a TOI/CTOI
host, and does any SPOC TCE of the star predict a transit within 0.3 d of the dip?

An unavailable list gives None (-> the gate is unmeasured), never an empty list (which would pass).
Every answer carries the lists' fetched_utc so a novelty claim can quote it.
"""
import datetime, os
import numpy as np

from . import data as _data

_CACHE = {}


def _mtime_utc(path):
    try:
        return datetime.datetime.fromtimestamp(os.path.getmtime(path), datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    except OSError:
        return ''


def lists():
    """(toi, ctoi, tce) DataFrames, loaded once per process. Any that fails is None."""
    if 'lists' in _CACHE:
        return _CACHE['lists']
    lc = _data.lc
    out = []
    for f in (lc.toi_table, lc.ctoi_table, lc.tce_tables):
        try:
            out.append(f())
        except Exception:
            out.append(None)
    toi, ctoi, tce = out
    if tce is not None and not tce.attrs.get('fetched_utc'):
        tce.attrs['fetched_utc'] = 'file date ' + _mtime_utc(lc._p('lists', 'spoc_tce_key.parquet'))
    _CACHE['lists'] = (toi, ctoi, tce)
    return _CACHE['lists']


def fetched():
    toi, ctoi, tce = lists()
    return {k: (v.attrs.get('fetched_utc', '') if v is not None else 'UNAVAILABLE')
            for k, v in (('toi', toi), ('ctoi', ctoi), ('tce', tce))}


def for_star(tic):
    """dict(known_periods, tce_periods, tce_epochs, host, names); None entries mean 'list unavailable'."""
    tic = int(tic)
    toi, ctoi, tce = lists()
    out = dict(fetched=fetched())
    if toi is None or ctoi is None:
        out.update(known_periods=None, host=None, names=None)
    else:
        a = toi[toi['TIC ID'] == tic]; b = ctoi[ctoi['TIC ID'] == tic]
        P = [float(x) for x in list(a['Period (days)']) + list(b['Period (days)']) if x == x and x is not None]
        out['known_periods'] = P
        out['host'] = bool(len(a) or len(b))
        out['names'] = [f'TOI {x}' for x in a['TOI']] + [f'CTOI {x}' for x in b['CTOI']]
    if tce is None:
        out.update(tce_periods=None, tce_epochs=None)
    else:
        c = tce[tce['ticid'] == tic]
        out['tce_periods'] = sorted(float(p) for p in c['tce_period'].dropna())
        out['tce_epochs'] = [(float(p), float(t0)) for p, t0 in zip(c['tce_period'], c['tce_time0bt']) if p == p and t0 == t0]
        out['tce_dicco_msky'] = [float(x) for x in c['tce_dicco_msky'].dropna()]
    return out


def tce_transit_near(epochs, t, window=0.3):
    """True if any TCE predicts a transit within `window` days of time t; None if the list is unavailable."""
    if epochs is None:
        return None
    for P, t0 in epochs:
        if not P > 0:
            continue
        n = np.round((t - t0) / P)
        if abs(t - (t0 + n * P)) < window:
            return True
    return False
