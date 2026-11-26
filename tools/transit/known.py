"""Is this signal already known? TOI, CTOI, NASA SPOC TCE and extra-catalogue cross-match.

Periodic signals: match at every period ratio n/m with n, m <= 10 (tools/gates.period_match), because
the search often locks on to 2-5x or 1/2-1/5 of the true period. Single dips: is the star a TOI/CTOI
host, and does any SPOC TCE of the star predict a transit within 0.3 d of the dip?

An unavailable list gives None (-> the gate is unmeasured), never an empty list (which would pass).
Every answer carries the lists' fetched_utc so a novelty claim can quote it.

Extra catalogues (EXTRA_LISTS) are published candidate lists that are not (yet) on ExoFOP, such as the
T16 Planet Hunt (Roth et al. 2026, ApJS 284, 19: 11,143 periodic + 411 single-dip candidates, of which
only 19 were CTOIs on 2026-11-26), and NASA's confirmed planets (Exoplanet Archive pscomppars), which
include planets from other surveys on stars that are not TOI hosts. Each entry is (name, loader). A loader takes no arguments and returns
a DataFrame with columns tic (int), period (float days, NaN for a single dip), t0 (float BTJD or NaN) and
label (str), with attrs['fetched_utc']; it raises if the list can't be had. Their periods join
known_periods, their labels join names, and a listed star counts as a known host. If any loader fails,
known_periods and host are None (unmeasured), never [].
"""
import datetime, os
import numpy as np

from . import data as _data

_CACHE = {}

T16_FILES = {      # Harvard Dataverse doi:10.7910/DVN/CWEUGW, file ids of the two candidate tables
    'periodic': 13605255,     # candidate_table.tab (TICID, P_med, Tc_med in BTJD, ...)
    'single': 13605256,       # singleTransit_candidate_table.tab (TICID, Tc in BTJD, ...)
}
T16_URL = 'https://dataverse.harvard.edu/api/access/datafile/%d'
T16_MAX_AGE_DAYS = 365       # a published, fixed catalogue: refresh yearly in case of an erratum


def _t16_raw(kind):
    """One T16 table as a DataFrame, cached in the shared cache under lists/t16_roth2026/."""
    import io
    import pandas as pd
    lc = _data.lc
    d = lc._p('lists', 't16_roth2026')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, kind + '.tsv')
    if not (os.path.exists(path) and lc._age_days(path) <= T16_MAX_AGE_DAYS):
        try:
            b = lc._http(T16_URL % T16_FILES[kind], allow_404=False)
            df = pd.read_csv(io.BytesIO(b), sep='\t')
            if 'TICID' not in df.columns or len(df) < 100:
                raise ValueError('T16 %s table looks wrong (%d rows, columns %s)' % (kind, len(df), list(df.columns)[:5]))
            lc._atomic_write(path, b)
        except Exception:
            if not os.path.exists(path):
                raise
            print('known: T16 %s download failed; using cached copy' % kind)
    df = pd.read_csv(path, sep='\t')
    df.attrs['fetched_utc'] = _mtime_utc(path)
    return df


def load_t16():
    """T16 Planet Hunt candidates in the EXTRA_LISTS shape."""
    import pandas as pd
    a, b = _t16_raw('periodic'), _t16_raw('single')
    pa = pd.to_numeric(a['P_med'], errors='coerce')
    per = pd.DataFrame({'tic': a['TICID'].astype(int), 'period': pa,
                        't0': pd.to_numeric(a['Tc_med'], errors='coerce'),
                        'label': ['T16 Roth+2026 P=%.5g' % x for x in pa]})
    sgl = pd.DataFrame({'tic': b['TICID'].astype(int), 'period': np.nan,
                        't0': pd.to_numeric(b['Tc'], errors='coerce'),
                        'label': ['T16 Roth+2026 single dip t=%.2f' % x for x in pd.to_numeric(b['Tc'], errors='coerce')]})
    out = pd.concat([per, sgl], ignore_index=True)
    out.attrs['fetched_utc'] = min(a.attrs['fetched_utc'], b.attrs['fetched_utc'])
    return out


NASA_PS_URL = 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync'
NASA_PS_QUERY = 'select tic_id, hostname, pl_orbper, pl_tranmid, disc_facility from pscomppars'
NASA_PS_MIN_ROWS = 4000      # ~6,000 confirmed planets have TIC ids; far fewer means a broken download


def load_nasa_ps():
    """NASA Exoplanet Archive confirmed planets (pscomppars) in the EXTRA_LISTS shape, refreshed daily."""
    import pandas as pd
    df = _data.lc._dated_list('nasa_pscomppars', NASA_PS_URL, 1.0, params={'query': NASA_PS_QUERY, 'format': 'csv'})
    need = {'tic_id', 'pl_orbper', 'pl_tranmid'}
    if len(df) < NASA_PS_MIN_ROWS or not need <= set(df.columns):
        raise ValueError('NASA pscomppars looks wrong (%d rows, columns %s)' % (len(df), list(df.columns)[:6]))
    tic = pd.to_numeric(df['tic_id'].astype(str).str.replace('TIC', '', regex=False).str.strip(), errors='coerce')
    keep = tic.notna()
    d = df[keep]
    P = pd.to_numeric(d['pl_orbper'], errors='coerce')
    tm = pd.to_numeric(d['pl_tranmid'], errors='coerce')
    out = pd.DataFrame({'tic': tic[keep].astype(int).values, 'period': P.values,
                        't0': (tm - 2457000.0).values,
                        'label': ['NASA confirmed planet of %s P=%.5g' % (h, p) for h, p in zip(d['hostname'], P)]})
    out.attrs['fetched_utc'] = df.attrs.get('fetched_utc', '')
    return out


EXTRA_LISTS = [('t16', load_t16), ('nasa_ps', load_nasa_ps)]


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


def extra_lists():
    """{name: DataFrame or None} for EXTRA_LISTS, loaded once per process. A failed loader gives None."""
    if 'extra' in _CACHE:
        return _CACHE['extra']
    extra = {}
    for name, loader in EXTRA_LISTS:
        try:
            extra[name] = loader()
        except Exception as ex:
            print('known: extra list %s unavailable (%s)' % (name, str(ex)[:120]))
            extra[name] = None
    _CACHE['extra'] = extra
    return extra


def fetched():
    toi, ctoi, tce = lists()
    pairs = [('toi', toi), ('ctoi', ctoi), ('tce', tce)] + list(extra_lists().items())
    return {k: (v.attrs.get('fetched_utc', '') if v is not None else 'UNAVAILABLE') for k, v in pairs}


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
        for name, df in extra_lists().items():
            if df is None:                  # fail closed: one missing list makes the answer unmeasured
                out.update(known_periods=None, host=None, names=None)
                break
            e = df[df['tic'] == tic]
            out['known_periods'] += [float(x) for x in e['period'] if x == x]
            out['host'] = out['host'] or bool(len(e))
            out['names'] += list(e['label'])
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
