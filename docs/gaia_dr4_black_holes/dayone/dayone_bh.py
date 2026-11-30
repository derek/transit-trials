"""Day-one runner for Search 4 (dark heavy companions / black hole candidates) on Gaia DR4.
Written 2026-11-30, before DR4 exists. It only ORCHESTRATES the frozen pieces; it changes no gate or number:
  gates      ../scripts/bh_gates.py   (frozen, hash in ../blackholes/HASHES.txt; checked at start)
  GB5 refit  ../scripts/bh_gb5.py     (frozen, same)
  plan       ../blackholes/prereg_bh_v1.yaml + prereg_bh_v1_addendum.yaml (frozen)
The fM / fM lower bound / a0-error recipe is copied from ../blackholes/dr3_rehearsal/dryrun.py (same draws,
same seed, same order), so DR3 numbers come out identical to the rehearsal (checked by `selftest`).

Plain words: download the table of star orbits first (one small query, filtered at the archive), run the cheap
tests on every orbit straight away, then fetch extra facts (star brightness and mass, speeds, neighbours) only
for the few orbits that are left. A star that reaches "Weak candidate" raises an ALERT line at once, before
the full report, but only after the recovery test (BH1, BH2, BH3 found; known impostors ruled out) has passed.

Stages (each writes its files into --out and can be re-run; later stages read earlier files):
  orbits    one ADQL query: every orbit with Thiele-Innes elements and fM > 0.3 Msun (server-side)  -> orbits.csv
  score     fM, its 2-sigma lower bound, a0 error (Monte Carlo, dryrun.py recipe)                -> scored.csv
  cheap     GB0-GB2 on every orbit (needs nothing else)                                         -> cheap.csv
  extra     side tables for GB0-GB2 survivors + known answers: brightness, FLAME, RV summary,
            neighbours within 2"                                                                -> extra.csv
  recovery  known answers (DR3 ids -> DR4 via dr3_neighbourhood, probable_match only)           -> recovery.csv
  tiers     all gates except GB5; tier per star; ALERTs                                         -> tiers.csv, REPORT.md
  gb5       (slow, separate command) DR4 epoch astrometry refit for survivors + 300-orbit control
Usage:
  python3 -I dayone_bh.py run  --release dr4 --out DIR [--source tap|local:DIR] [--mirrors mirror_status.json]
  python3 -I dayone_bh.py gb5  --release dr4 --out DIR [--ids survivors|control|ID,ID] [--processes 4]
  python3 -I dayone_bh.py selftest            (DR3 rehearsal numbers reproduced + alert/halt logic go red on purpose)
An outage, timeout, HTML page or empty answer is never a pass: the stage records 'unmeasured' and says so.
"""
import argparse, csv, datetime, hashlib, io, json, os, re, ssl, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                                  # discovery-gaia-dr4/
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import bh_gates as B                                          # noqa: E402  (frozen)

UA = {'User-Agent': 'transit-trials-dayone/1.0'}
CTX = ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE') or os.environ.get('REQUESTS_CA_BUNDLE') or None)
TAP = {'ari_heidelberg': 'https://gaia.ari.uni-heidelberg.de/tap', 'esa_archive': 'https://gea.esac.esa.int/tap-server/tap',
       'aip_potsdam': 'https://gaia.aip.de/tap'}
# Where each column lives. DR4 (draft data model, June 2026): gaia_source holds only ~2 of 2.8 billion sources,
# so star facts come from the all_source_* tables; RV summary moved to all_source_rvs; FLAME lives in ap_xp.
TABLES = {
    'dr3': dict(orbit='gaiadr3.nss_two_body_orbit', type_col='nss_solution_type', astro='gaiadr3.gaia_source',
                phot='gaiadr3.gaia_source', rvs='gaiadr3.gaia_source', ap='gaiadr3.astrophysical_parameters',
                cone_astro='gaiadr3.gaia_source', cone_phot=None, neigh=None, novelty=['gaiadr3.vari_compact_companion']),
    'dr4': dict(orbit='gaiadr4.nss_two_body_orbit', type_col='solution_type', astro='gaiadr4.all_source_astrometry',
                phot='gaiadr4.all_source_photometry', rvs='gaiadr4.all_source_rvs', ap='gaiadr4.ap_xp',
                cone_astro='gaiadr4.all_source_astrometry', cone_phot='gaiadr4.all_source_photometry',
                neigh='gaiadr4.dr3_neighbourhood', novelty=['gaiadr4.bh_two_body_orbit', 'gaiadr4.vari_compact_companion']),
}
ORBIT_COLS = ['source_id', 'TYPE', 'ra', 'dec', 'period', 'period_error', 'eccentricity', 'eccentricity_error',
              'significance', 'parallax', 'parallax_error', 'a_thiele_innes', 'b_thiele_innes', 'f_thiele_innes',
              'g_thiele_innes', 'a_thiele_innes_error', 'b_thiele_innes_error', 'f_thiele_innes_error', 'g_thiele_innes_error']
FROZEN = ['prereg_bh_v1.yaml', '../scripts/bh_gates.py', '../scripts/test_bh_gates.py', 'prereg_bh_v1_addendum.yaml',
          'dr3_rehearsal/rehearse_addendum.py', 'dr3_rehearsal/write_verdicts.py', '../scripts/bh_gb5.py',
          '../scripts/test_bh_gb5.py', 'gb5_selftest.json']

# Known answers, from prereg_bh_v1.yaml recovery_test and the addendum (read from the files at run time too).
MUST_PASS = {4373465352415301632: 'Gaia BH1', 5870569352746779008: 'Gaia BH2', 4318465066420528000: 'Gaia BH3'}


# ---------------------------------------------------------------- small helpers
def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


class Log:
    def __init__(self, out):
        self.f = open(os.path.join(out, 'run_log.txt'), 'a'); self.t0 = time.time()

    def __call__(self, *a):
        line = f'[{now()} +{time.time() - self.t0:7.1f}s] ' + ' '.join(str(x) for x in a)
        print(line, flush=True); self.f.write(line + '\n'); self.f.flush()


def alert(out, log, kind, text, **data):
    """Write an alert at once: one JSON line in alerts.jsonl and an 'ALERT' line on stdout.
    The Claude session running this watches stdout (Monitor) and posts each ALERT to the project chat."""
    rec = dict(utc=now(), kind=kind, text=text, **data)
    with open(os.path.join(out, 'alerts.jsonl'), 'a') as fh:
        fh.write(json.dumps(rec, default=str) + '\n')
    log(f'ALERT [{kind}] {text}')
    cmd = os.environ.get('DAYONE_ALERT_CMD')                   # optional extra hook (e.g. a notifier); never required
    if cmd:
        os.system(cmd + ' ' + json.dumps(json.dumps(rec, default=str)))


def check_frozen():
    """Every frozen file still has the hash written on 28 Nov. Returns list of problems (empty = OK)."""
    hp = os.path.join(ROOT, 'blackholes', 'HASHES.txt')
    want = re.findall(r'^([0-9a-f]{64})\s+(\S+)', open(hp).read(), re.M)
    bad = []
    for h, name in want:
        p = os.path.normpath(os.path.join(ROOT, 'blackholes', name))
        got = hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else 'missing'
        if got != h:
            bad.append(f'{name}: {got[:12]} != {h[:12]}')
    return bad


# ---------------------------------------------------------------- TAP access (fail-closed)
class Unmeasured(Exception):
    pass


def _http(url, data=None, timeout=300, method=None):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers=UA, method=method)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.status, r.read(), r.geturl()


def _csv_or_raise(body, what):
    b = body.lstrip(b'\xef\xbb\xbf')
    head = b.lstrip()[:200].lower()
    if not b.strip() or head.startswith(b'<!doctype') or head.startswith(b'<html'):
        raise Unmeasured(f'{what}: HTML page or empty body, not data')
    if head.startswith(b'<?xml') or head.startswith(b'<votable'):
        if b'QUERY_STATUS" value="ERROR' in b or b'value="ERROR"' in b:
            raise Unmeasured(f'{what}: server error ' + re.sub(rb'\s+', b' ', b[:600]).decode('utf8', 'replace'))
        from astropy.io.votable import parse_single_table     # AIP answers VOTable only
        return parse_single_table(io.BytesIO(b)).to_table().to_pandas()
    return pd.read_csv(io.BytesIO(b))


def tap_query(base, adql, maxrec, log, what, sync_timeout=300, async_wait=1800):
    """Sync first; on timeout or error, the same query as an async job. Returns a DataFrame; raises Unmeasured."""
    params = dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', RESPONSEFORMAT='csv', MAXREC=str(maxrec), QUERY=adql)
    t0 = time.time()
    try:
        st, body, _ = _http(base + '/sync', params, timeout=sync_timeout)
        df = _csv_or_raise(body, what)
        log(f'{what}: {len(df)} rows via sync {base} in {time.time() - t0:.0f}s')
        return df
    except Unmeasured as e:
        log(f'{what}: sync gave no data ({e}); trying async')
    except Exception as e:
        log(f'{what}: sync failed ({type(e).__name__}: {str(e)[:120]}); trying async')
    try:
        p = dict(params, PHASE='RUN')
        req = urllib.request.Request(base + '/async', data=urllib.parse.urlencode(p).encode(), headers=UA)
        opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=CTX), _NoRedirect())
        try:
            r = opener.open(req, timeout=120); job = r.headers.get('Location') or r.geturl()
        except urllib.error.HTTPError as e:                   # 303 See Other carries the job URL
            job = e.headers.get('Location')
        if not job:
            raise Unmeasured(f'{what}: async job not created')
        if job.startswith('/'):
            job = urllib.parse.urljoin(base, job)
        t1 = time.time()
        while time.time() - t1 < async_wait:
            _, ph, _ = _http(job + '/phase', timeout=60); ph = ph.decode().strip()
            if ph == 'COMPLETED':
                _, body, _ = _http(job + '/results/result', timeout=600)
                df = _csv_or_raise(body, what)
                log(f'{what}: {len(df)} rows via async {base} in {time.time() - t0:.0f}s'); return df
            if ph in ('ERROR', 'ABORTED'):
                _, err, _ = _http(job + '/error', timeout=60)
                raise Unmeasured(f'{what}: async {ph}: {err[:300]!r}')
            time.sleep(10)
        raise Unmeasured(f'{what}: async still running after {async_wait}s')
    except Unmeasured:
        raise
    except Exception as e:
        raise Unmeasured(f'{what}: async failed ({type(e).__name__}: {str(e)[:160]})')


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def mirror_order(path, log):
    """TAP mirrors in the order mirror_probe.py found live; if no probe file, the planned order."""
    if path and os.path.exists(path):
        st = json.load(open(path))
        order = [k for k in st.get('use_for_source_tables', []) if k in TAP]
        log(f'mirrors from {path} (checked {st.get("checked_utc")}): {order or "NONE LIVE"}')
        return order
    log('no mirror_status.json: using planned order ari, esa, aip')
    return ['ari_heidelberg', 'esa_archive', 'aip_potsdam']


def query_any(mirrors, adql, maxrec, log, what, **kw):
    errs = []
    for m in mirrors:
        try:
            return tap_query(TAP[m], adql, maxrec, log, f'{what} [{m}]', **kw), m
        except Unmeasured as e:
            errs.append(str(e)); log(str(e))
    raise Unmeasured(f'{what}: every mirror failed: ' + ' | '.join(errs))


# ---------------------------------------------------------------- local stand-in source (rehearsal)
class Local:
    """Answers the same questions from DR4-shaped CSV files (make_standin.py), so the rehearsal runs every
    code path except the network. Files: <table name>.csv, e.g. gaiadr4.nss_two_body_orbit.csv."""
    def __init__(self, d):
        self.d = d; self.cache = {}

    def table(self, name):
        if name not in self.cache:
            p = os.path.join(self.d, name + '.csv')
            if not os.path.exists(p):
                raise Unmeasured(f'local stand-in has no {name}')
            self.cache[name] = pd.read_csv(p)
        return self.cache[name]


# ---------------------------------------------------------------- stage: orbits
A0_SQL = ('SQRT( (POWER({p}a_thiele_innes,2)+POWER({p}b_thiele_innes,2)+POWER({p}f_thiele_innes,2)+POWER({p}g_thiele_innes,2))/2'
          ' + SQRT( POWER((POWER({p}a_thiele_innes,2)+POWER({p}b_thiele_innes,2)+POWER({p}f_thiele_innes,2)'
          '+POWER({p}g_thiele_innes,2))/2,2) - POWER({p}a_thiele_innes*{p}g_thiele_innes - {p}b_thiele_innes*{p}f_thiele_innes,2) ) )')


def orbit_adql(T, id_lo=None, id_hi=None):
    cols = ', '.join(('o.' + T['type_col'] + ' AS solution_type') if c == 'TYPE' else 'o.' + c for c in ORBIT_COLS)
    a0 = A0_SQL.format(p='o.')
    w = (f'o.a_thiele_innes IS NOT NULL AND o.parallax > 0 AND o.period > 0 AND '
         f'POWER({a0} / o.parallax, 3) / POWER(o.period/365.25, 2) > 0.3')
    if id_lo is not None:
        w += f' AND o.source_id >= {id_lo} AND o.source_id < {id_hi}'
    return f'SELECT {cols} FROM {T["orbit"]} AS o WHERE {w}'


def stage_orbits(a, T, src, log):
    out = os.path.join(a.out, 'orbits.csv')
    if isinstance(src, Local):
        o = src.table(T['orbit']).rename(columns={T['type_col']: 'solution_type'})
        o = o[o.a_thiele_innes.notna() & (o.parallax > 0) & (o.period > 0)].copy()
        a0 = _a0(o.a_thiele_innes, o.b_thiele_innes, o.f_thiele_innes, o.g_thiele_innes)
        o = o[(a0 / o.parallax) ** 3 / (o.period / 365.25) ** 2 > 0.3]
        o = o[['solution_type' if c == 'TYPE' else c for c in ORBIT_COLS]]
        mirror = 'local'
    else:
        maxrec = 2_000_000
        o, mirror = query_any(src, orbit_adql(T), maxrec, log, 'orbit table (fM > 0.3)')
        if len(o) >= maxrec:                               # truncated: split by source_id range, never keep a partial list
            log('orbit query hit MAXREC: splitting into 16 source_id ranges')
            edges = np.linspace(0, 2 ** 63, 17).astype(object)
            parts = [query_any([mirror], orbit_adql(T, int(edges[i]), int(edges[i + 1])), maxrec, log, f'orbit part {i}')[0]
                     for i in range(16)]
            o = pd.concat(parts)
            if any(len(p) >= maxrec for p in parts):
                raise Unmeasured('orbit table still truncated after splitting')
    o.columns = [c.lower() for c in o.columns]
    o = o.drop_duplicates('source_id', keep='first') if o.source_id.duplicated().any() and \
        (o.groupby('source_id').size() > 1).sum() == 0 else o
    if not len(o):
        raise Unmeasured('orbit table empty')
    o.to_csv(out, index=False)
    log(f'orbits: {len(o)} solutions with fM > 0.3 Msun from {mirror}; by type: '
        + ', '.join(f'{k} {v}' for k, v in o.solution_type.value_counts().items()))
    return o


# ---------------------------------------------------------------- stage: score (dryrun.py recipe, unchanged)
def _a0(A, B_, F, G):
    u = (A * A + B_ * B_ + F * F + G * G) / 2; v = A * G - B_ * F
    return np.sqrt(u + np.sqrt(np.clip(u * u - v * v, 0, None)))


def score(d):
    """Copy of dryrun.py: one generator seeded 1, rows in file order, 4000 draws for fM_lo2s then 2000 for a0_err."""
    d = d.copy()
    P = d.period / 365.25
    d['a0'] = _a0(d.a_thiele_innes, d.b_thiele_innes, d.f_thiele_innes, d.g_thiele_innes)
    d['fM'] = (d.a0 / d.parallax) ** 3 / P ** 2
    rs = np.random.default_rng(1); lo = []
    for _, r in d.iterrows():
        n = 4000
        A = rs.normal(r.a_thiele_innes, r.a_thiele_innes_error, n); Bt = rs.normal(r.b_thiele_innes, r.b_thiele_innes_error, n)
        F = rs.normal(r.f_thiele_innes, r.f_thiele_innes_error, n); G = rs.normal(r.g_thiele_innes, r.g_thiele_innes_error, n)
        pl = rs.normal(r.parallax, r.parallax_error, n)
        pp = rs.normal(r.period, r.period_error if r.period_error == r.period_error else 0, n) / 365.25
        f = (_a0(A, Bt, F, G) / np.where(pl > 0, pl, np.nan)) ** 3 / pp ** 2
        lo.append(np.nanpercentile(f, 2.275))
    d['fM_lo2s'] = lo
    sa = []
    for _, r in d.iterrows():
        A = rs.normal(r.a_thiele_innes, r.a_thiele_innes_error, 2000); Bt = rs.normal(r.b_thiele_innes, r.b_thiele_innes_error, 2000)
        F = rs.normal(r.f_thiele_innes, r.f_thiele_innes_error, 2000); G = rs.normal(r.g_thiele_innes, r.g_thiele_innes_error, 2000)
        sa.append(np.std(_a0(A, Bt, F, G)))
    d['a0_err'] = sa
    return d


# ---------------------------------------------------------------- stage: cheap gates GB0-GB2 on everything
CHEAP = ('GB0 orbit quality', 'GB1 dark mass bound > 3 Msun', 'GB2 not a Gaia artefact')


def cheap(d):
    rows = []
    for _, r in d.iterrows():
        s = r.to_dict(); s['a0_error'] = r['a0_err']
        res = {g: st for g, st, _ in B.gates(s) if g in CHEAP}
        rows.append(dict(source_id=int(r.source_id), **{g.split()[0]: res[g] for g in CHEAP}))
    c = pd.DataFrame(rows)
    c['cheap_pass'] = (c[['GB0', 'GB1', 'GB2']] == 'pass').all(axis=1)
    c['gap_list'] = (d.fM_lo2s.between(1.0, 3.0)).values          # information only (prereg fM_gap)
    return c


# ---------------------------------------------------------------- stage: extra facts for the few left
def ids_sql(ids):
    return ','.join(str(int(i)) for i in ids)


def fetch_side(T, src, ids, log):
    """brightness / colour / RUWE / ipd (astro+phot), RV summary (rvs), FLAME (ap). Returns DataFrame by source_id.
    Missing star in a table = NaN = later 'unmeasured', never pass."""
    ids = sorted(set(int(i) for i in ids))
    if not ids:
        return pd.DataFrame(columns=['source_id'])
    want = [(T['astro'], ['ruwe', 'ipd_frac_multi_peak']), (T['phot'], ['phot_g_mean_mag', 'bp_rp']),
            (T['rvs'], ['rv_amplitude_robust', 'rv_nb_transits']), (T['ap'], ['lum_flame', 'mass_flame_lower', 'evolstage_flame'])]
    merged = {}
    for tab, cols in want:                                   # same table in DR3 -> merge columns
        merged.setdefault(tab, []).extend(cols)
    out = pd.DataFrame({'source_id': ids})
    for tab, cols in merged.items():
        if isinstance(src, Local):
            t = src.table(tab); part = t[t.source_id.isin(ids)][['source_id'] + cols]
        else:
            chunks = [ids[i:i + 1000] for i in range(0, len(ids), 1000)]
            def one(ch):
                q = f'SELECT source_id, {", ".join(cols)} FROM {tab} WHERE source_id IN ({ids_sql(ch)})'
                return query_any(src, q, 10000, log, f'{tab} ({len(ch)} ids)')[0]
            with ThreadPoolExecutor(4) as ex:
                part = pd.concat(list(ex.map(one, chunks)))
            part.columns = [c.lower() for c in part.columns]
        out = out.merge(part.drop_duplicates('source_id'), on='source_id', how='left')
    return out


def neighbours(T, src, rows, log, radius=2.0):
    """True if a source within 2" is brighter than G_target + 4; False if none; None if it can't be told
    (query failed, or a neighbour has no G). None -> GB6 unmeasured."""
    res = {}
    for _, r in rows.iterrows():
        sid, ra, dec, g = int(r.source_id), r.ra, r.dec, r.phot_g_mean_mag
        if not np.all(np.isfinite([ra, dec, g])):
            res[sid] = None; continue
        try:
            if isinstance(src, Local):
                a = src.table(T['cone_astro'])
                if T['cone_phot']:
                    a = a.merge(src.table(T['cone_phot'])[['source_id', 'phot_g_mean_mag']], on='source_id', how='left',
                                suffixes=('_x', ''))
                sep = 3600 * np.degrees(np.arccos(np.clip(np.sin(np.radians(dec)) * np.sin(np.radians(a.dec)) +
                      np.cos(np.radians(dec)) * np.cos(np.radians(a.dec)) * np.cos(np.radians(a.ra - ra)), -1, 1)))
                n = a[(sep < radius) & (a.source_id != sid)]
            else:
                if T['cone_phot']:
                    q = (f"SELECT a.source_id, p.phot_g_mean_mag FROM {T['cone_astro']} AS a LEFT JOIN {T['cone_phot']} AS p "
                         f"ON p.source_id = a.source_id WHERE 1=CONTAINS(POINT('ICRS', a.ra, a.dec), "
                         f"CIRCLE('ICRS', {ra}, {dec}, {radius / 3600}))")
                else:
                    q = (f"SELECT source_id, phot_g_mean_mag FROM {T['cone_astro']} WHERE 1=CONTAINS(POINT('ICRS', ra, dec), "
                         f"CIRCLE('ICRS', {ra}, {dec}, {radius / 3600}))")
                n, _ = query_any(src, q, 1000, log, f'neighbours of {sid}', sync_timeout=120, async_wait=300)
                n.columns = [c.lower() for c in n.columns]
                if not (n.source_id == sid).any():              # the cone must find the star itself, or the answer is void
                    res[sid] = None; continue
                n = n[n.source_id != sid]
            if n.phot_g_mean_mag.isna().any():
                res[sid] = None if not (n.phot_g_mean_mag < g + 4).any() else True
            else:
                res[sid] = bool((n.phot_g_mean_mag < g + 4).any())
        except Unmeasured as e:
            log(str(e)); res[sid] = None
    return res


# ---------------------------------------------------------------- known answers
def known_answers():
    import yaml
    v1 = yaml.safe_load(open(os.path.join(ROOT, 'blackholes', 'prereg_bh_v1.yaml')))['recovery_test']
    ad = yaml.safe_load(open(os.path.join(ROOT, 'blackholes', 'prereg_bh_v1_addendum.yaml')))['recovery_test_additions']
    k = {int(x['dr3_id']): (x['name'], 'must pass') for x in v1['must_pass_GB0_to_GB3_and_GB6']}
    for x in v1['must_be_ruled_out_or_absent']:
        k[int(x['dr3_id'])] = ('v1 impostor', 'must fail')
    for x in ad['must_be_ruled_out_or_absent']['el_badry_2023_appendix_E']['add']:
        k[int(x['dr3_id'])] = ('El-Badry+2023 spurious', 'must fail')
    for i in ad['must_be_ruled_out_or_absent']['el_badry_2024b_rv_spurious']['add']:
        k[int(i)] = ('El-Badry+2024b spurious', 'must fail')
    for i in ad['must_not_reach_black_hole_list']['el_badry_2024b_neutron_stars']['add']:
        k[int(i)] = ('El-Badry+2024b neutron star', 'must fail')
    assert set(MUST_PASS) == {i for i, v in k.items() if v[1] == 'must pass'}
    return k


def dr4_ids_for(T, src, dr3_ids, log):
    """DR3 -> DR4 via dr3_neighbourhood, probable_match only, exactly one match; else None (gaia.dr4_id_match unmeasured)."""
    if T['neigh'] is None:
        return {i: i for i in dr3_ids}
    if isinstance(src, Local):
        t = src.table(T['neigh'])
    else:
        t, _ = query_any(src, f"SELECT source_id, dr3_source_id, angular_distance, magnitude_difference, probable_match "
                              f"FROM {T['neigh']} WHERE dr3_source_id IN ({ids_sql(dr3_ids)})", 10000, log, 'dr3_neighbourhood')
        t.columns = [c.lower() for c in t.columns]
    pm = t.probable_match.astype(str).str.lower().isin(['true', '1', 't'])
    out = {}
    for i in dr3_ids:
        m = t[(t.dr3_source_id == i) & pm]
        out[i] = int(m.source_id.iloc[0]) if len(m) == 1 else None
    return out


def novelty(T, src, ids, log):
    """Label, not a gate (prereg `novelty`): is each star in the Gaia team's own DR4 lists (bh_two_body_orbit =
    their dormant black holes; vari_compact_companion)? True / False / None (could not check)."""
    out = {int(i): {} for i in ids}
    if not ids:
        return out
    for tab in T.get('novelty', []):
        try:
            if isinstance(src, Local):
                t = src.table(tab)
            else:
                t, _ = query_any(src, f'SELECT source_id FROM {tab} WHERE source_id IN ({ids_sql(ids)})', 10000, log, tab)
                t.columns = [c.lower() for c in t.columns]
            have = set(int(x) for x in t.source_id)
            for i in out:
                out[i][tab] = i in have
        except Unmeasured as e:
            log(f'novelty {tab}: unmeasured ({e})')
            for i in out:
                out[i][tab] = None
    return out


# ---------------------------------------------------------------- full gates for one star
def star_dict(r, side, nb):
    s = dict(r); s['a0_error'] = r['a0_err']
    A, Bt, F, G = r['a_thiele_innes'], r['b_thiele_innes'], r['f_thiele_innes'], r['g_thiele_innes']
    a0 = _a0(A, Bt, F, G); inc = np.arccos(np.clip((A * G - Bt * F) / a0 ** 2, -1, 1))
    s['K_pred'] = 2 * np.pi * (a0 / r['parallax']) * abs(np.sin(inc)) / ((r['period'] / 365.25) * np.sqrt(1 - r['eccentricity'] ** 2)) * 4.74
    if side is not None:
        for k in ('ipd_frac_multi_peak', 'rv_amplitude_robust', 'rv_nb_transits', 'phot_g_mean_mag', 'bp_rp', 'ruwe'):
            s[k] = side.get(k, np.nan)
        L, mlo, ev = side.get('lum_flame', np.nan), side.get('mass_flame_lower', np.nan), side.get('evolstage_flame', np.nan)
        if np.isfinite(L):
            giant = (ev > 420) if np.isfinite(ev) else False             # rehearse.py rule (giants: 0.6 Msun, prereg GB3)
            s['lum_star'] = L; s['m1_lo'] = 0.6 if giant else mlo
    s['nb_bright_within_2as'] = nb if nb in (True, False) else None
    s['refit'] = r.get('refit') if isinstance(r.get('refit'), dict) else None
    return s


def run_tiers(d, c, side, nbs, refits=None):
    rows = []
    sd = side.set_index('source_id') if len(side) else pd.DataFrame()
    for _, r in d[d.source_id.isin(c[c.cheap_pass].source_id)].iterrows():
        sid = int(r.source_id)
        rr = r.to_dict()
        if refits and sid in refits:
            rr['refit'] = refits[sid]
        s = star_dict(rr, sd.loc[sid].to_dict() if sid in sd.index else {}, nbs.get(sid))
        res = B.gates(s)
        rows.append(dict(source_id=sid, tier=B.tier(res), fM=r.fM, fM_lo2s=r.fM_lo2s, period=r.period, e=r.eccentricity,
                         G=s.get('phot_g_mean_mag'), ruwe=s.get('ruwe'),
                         **{g.split()[0]: st for g, st, _ in res}, **{g.split()[0] + '_val': v for g, _, v in res}))
    return pd.DataFrame(rows)


def recovery(d, c, tiers, known, idmap):
    rows = []
    tset = tiers.set_index('source_id') if len(tiers) else pd.DataFrame()
    cset = c.set_index('source_id')
    for dr3, (name, exp) in known.items():
        sid = idmap.get(dr3)
        if sid is None:
            st, gates_ = ('no unique DR4 match' if exp == 'must pass' else 'absent'), {}
        elif sid not in cset.index:
            st, gates_ = 'absent (no orbit with fM > 0.3)', {}
        elif sid in tset.index:
            st = tset.loc[sid, 'tier']; gates_ = {g: tset.loc[sid, g] for g in ('GB0', 'GB1', 'GB2', 'GB3', 'GB4', 'GB5', 'GB6')}
        else:
            st = 'Ruled out'; gates_ = {g: cset.loc[sid, g] for g in ('GB0', 'GB1', 'GB2')}
        if exp == 'must pass':
            ok = all(gates_.get(g) == 'pass' for g in ('GB0', 'GB1', 'GB2', 'GB3', 'GB6'))
        else:
            ok = st == 'Ruled out' or st.startswith('absent')
        rows.append(dict(dr3_id=dr3, dr4_id=sid, name=name, expected=exp, result=st, ok=ok, **gates_))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- report
def md(df):
    """Markdown table without the optional tabulate package (not installed in fresh sessions)."""
    f = lambda v: f'{v:.3g}' if isinstance(v, (float, np.floating)) else str(v)
    return '\n'.join(['| ' + ' | '.join(map(str, df.columns)) + ' |', '|' + '---|' * len(df.columns)] +
                     ['| ' + ' | '.join(f(v) for v in r) + ' |' for r in df.itertuples(index=False)])


TIER_ORDER = ['Vetted', 'Weak candidate', 'Unconfirmed signal', 'Ruled out']


def report(a, d, c, tiers, rec, halted, mirror_note, timings):
    L = [f'# Search 4 day-one result ({a.release.upper()}, {now()})', '']
    n_pass = int(c.cheap_pass.sum())
    known_dr4 = set(rec.dr4_id.dropna().astype('int64')) if len(rec) else set()
    tiers = tiers[~tiers.source_id.isin(known_dr4)] if len(tiers) else tiers     # headline = new stars only
    counts = tiers.tier.value_counts().to_dict() if len(tiers) else {}
    top = [t for t in TIER_ORDER[:2] if counts.get(t)]
    if halted:
        L += ['**Result: the search stopped at the recovery test, as the frozen plan requires.** '
              'A known answer came out wrong, so no star from this run is reported as a candidate. Details below.', '']
    else:
        L += [f'**Result: {sum(counts.get(t, 0) for t in TIER_ORDER[:2])} new star(s) reached Weak candidate or better; '
              f'{counts.get("Unconfirmed signal", 0)} unconfirmed signal(s); the recovery test passed '
              '(known black holes found, known impostors ruled out).** '
              'Every candidate here still needs our own refit of the Gaia positions (GB5), the expensive checks and the '
              'literature look-up before anything is shared. Candidate, never "black hole confirmed".', '']
    L += ['## Funnel', '', '| Step | Stars |', '|---|---|',
          f'| Orbits with fM > 0.3 Msun (server-side cut) | {len(d)} |',
          f'| Pass GB0 orbit quality | {int((c.GB0 == "pass").sum())} |',
          f'| Pass GB1 dark mass > 3 Msun | {int((c.GB1 == "pass").sum())} |',
          f'| Pass GB0-GB2 (cheap gates) | {n_pass} |'] + \
         [f'| Tier (new stars, known answers left out): {t} | {counts.get(t, 0)} |' for t in TIER_ORDER] + \
         [f'| 1-3 Msun "mass gap" list (information only) | {int(c.gap_list.sum())} |', '']
    L += ['## Recovery test (known answers)', '', md(rec) if len(rec) else '(none)', '']
    if len(tiers):
        show = tiers[tiers.tier != 'Ruled out'].sort_values('fM_lo2s', ascending=False)
        L += ['## Stars not ruled out', '', md(show.drop(columns=[x for x in show.columns if x.endswith('_val')]))
              if len(show) else '(none)', '']
    L += ['## Run', '', f'- Data: {mirror_note}', f'- Gates: scripts/bh_gates.py V1 (frozen; hashes checked at start)',
          '- GB5 (own refit of DR4 epoch astrometry) is run separately (`dayone_bh.py gb5`); until then the best tier is Weak candidate.',
          '- Stage times: ' + ', '.join(f'{k} {v:.0f}s' for k, v in timings.items()), '']
    open(os.path.join(a.out, 'REPORT.md'), 'w').write('\n'.join(L))


# ---------------------------------------------------------------- run
def cmd_run(a):
    os.makedirs(a.out, exist_ok=True); log = Log(a.out); timings = {}
    bad = check_frozen()
    if bad:
        alert(a.out, log, 'halt', 'Frozen Search 4 files changed since 28 Nov; not running: ' + '; '.join(bad)); return 2
    log(f'frozen files OK; release {a.release}; source {a.source}')
    T = TABLES[a.release]
    src = Local(a.source.split(':', 1)[1]) if a.source.startswith('local:') else mirror_order(a.mirrors, log)
    if not isinstance(src, Local) and not src:
        alert(a.out, log, 'outage', 'No Gaia mirror serves DR4 tables yet: Search 4 not started (unmeasured).'); return 1
    t = time.time()
    try:
        o = stage_orbits(a, T, src, log)
    except Unmeasured as e:
        alert(a.out, log, 'outage', f'Orbit table could not be downloaded: {e} (unmeasured, nothing judged).'); return 1
    timings['orbits'] = time.time() - t; t = time.time()
    d = score(o); d.to_csv(os.path.join(a.out, 'scored.csv'), index=False); timings['score'] = time.time() - t; t = time.time()
    c = cheap(d); c.to_csv(os.path.join(a.out, 'cheap.csv'), index=False); timings['cheap'] = time.time() - t; t = time.time()
    log(f'cheap gates: {int(c.cheap_pass.sum())} of {len(c)} pass GB0-GB2 (GB0 {int((c.GB0 == "pass").sum())}, '
        f'GB1 {int((c.GB1 == "pass").sum())}, GB2 {int((c.GB2 == "pass").sum())}); gap list {int(c.gap_list.sum())}')
    known = known_answers()
    try:
        idmap = dr4_ids_for(T, src, list(known), log)
    except Unmeasured as e:
        log(f'known-answer id match unmeasured: {e}'); idmap = {i: None for i in known}
    want = set(c[c.cheap_pass].source_id) | {i for i in idmap.values() if i is not None and i in set(c.source_id)}
    try:
        side = fetch_side(T, src, want, log)
    except Unmeasured as e:
        log(f'side tables unmeasured: {e}'); side = pd.DataFrame({'source_id': sorted(want)})
    rows = d[d.source_id.isin(want)].merge(side[['source_id'] + [x for x in ('phot_g_mean_mag',) if x in side]], on='source_id', how='left')
    nbs = neighbours(T, src, rows, log)
    ex = side.copy(); ex['nb_bright_within_2as'] = ex.source_id.map(nbs); ex.to_csv(os.path.join(a.out, 'extra.csv'), index=False)
    timings['extra'] = time.time() - t; t = time.time()
    cc = c.copy(); cc.loc[cc.source_id.isin(want), 'cheap_pass'] = True    # knowns get the full gates too (recovery test)
    tiers_all = run_tiers(d, cc, side, nbs)
    rec = recovery(d, c, tiers_all, known, idmap); rec.to_csv(os.path.join(a.out, 'recovery.csv'), index=False)
    tiers = tiers_all[tiers_all.source_id.isin(c[c.cheap_pass].source_id)]
    tiers.to_csv(os.path.join(a.out, 'tiers.csv'), index=False); timings['tiers'] = time.time() - t
    must_fail_wrong = rec[(rec.expected == 'must fail') & ~rec.ok]
    must_pass = rec[rec.expected == 'must pass']
    expect_bh3_absent = a.release == 'dr3'                            # BH3 has no DR3 orbit (period longer than DR3)
    mp_bad = must_pass[~must_pass.ok & ~((must_pass.name == 'Gaia BH3') & expect_bh3_absent)]
    halted = bool(len(mp_bad) or len(must_fail_wrong))
    report(a, d, c, tiers, rec, halted, f'{a.source} ({a.release})', timings)
    if halted:
        alert(a.out, log, 'halt', 'Recovery test failed, search stopped as the frozen plan says: '
              + '; '.join(f'{r["name"]} ({r.expected}) -> {r.result}' for _, r in pd.concat([mp_bad, must_fail_wrong]).iterrows()),
              report=os.path.join(a.out, 'REPORT.md'))
        return 3
    known_dr4 = {i for i in idmap.values() if i is not None}
    new = tiers[tiers.tier.isin(['Vetted', 'Weak candidate']) & ~tiers.source_id.isin(known_dr4)]
    nov = novelty(T, src, list(tiers[tiers.tier != 'Ruled out'].source_id), log)
    pd.DataFrame([dict(source_id=k, **v) for k, v in nov.items()]).to_csv(os.path.join(a.out, 'novelty.csv'), index=False)
    for _, r in new.iterrows():
        lab = nov.get(int(r.source_id), {})
        listed = [t.split('.')[-1] for t, v in lab.items() if v is True]
        unk = [t.split('.')[-1] for t, v in lab.items() if v is None]
        note = ('ALSO in Gaia team list(s): ' + ', '.join(listed) + '. ') if listed else \
               ('Not in Gaia team lists checked. ' if not unk else f'Gaia team list check unmeasured ({", ".join(unk)}). ')
        alert(a.out, log, 'candidate', f'Gaia {a.release.upper()} {r.source_id}: {r.tier} (dark mass lower bound '
              f'{r.fM_lo2s:.1f} Msun, period {r.period:.0f} d, G {r.G:.1f}). {note}Not yet: GB5 refit, expensive checks, '
              'SIMBAD/ADS look-up.', source_id=int(r.source_id), tier=r.tier, in_dpac_lists=listed)
    alert(a.out, log, 'done', f'Search 4 first pass finished: recovery test passed; {len(new)} new star(s) at Weak candidate '
          f'or better; {int((tiers.tier == "Unconfirmed signal").sum())} unconfirmed signal(s). Report: {a.out}/REPORT.md',
          n_candidates=len(new))
    return 0


# ---------------------------------------------------------------- GB5 (slow; separate command)
def fetch_epoch_astrometry(sid, release, cache_dir, log):
    """DR4 epoch astrometry for one source via ESA DataLink, as VOTable (keeps the per-CCD arrays).
    Returns list of row dicts for bh_gb5.transits_from_epoch_astrometry; raises Unmeasured."""
    p = os.path.join(cache_dir, f'epoch_astrometry_{sid}.xml')
    if not os.path.exists(p) or os.path.getsize(p) == 0:
        url = ('https://gea.esac.esa.int/data-server/data?' + urllib.parse.urlencode(dict(
            RETRIEVAL_TYPE='EPOCH_ASTROMETRY', ID=f'Gaia {release.upper()} {sid}', RELEASE=f'Gaia {release.upper()}',
            FORMAT='votable', VALID_DATA='false', DATA_STRUCTURE='INDIVIDUAL')))
        try:
            st, body, _ = _http(url, timeout=300)
        except Exception as e:
            raise Unmeasured(f'epoch astrometry {sid}: {type(e).__name__} {str(e)[:100]}')
        if body.lstrip()[:5].lower() in (b'<!doc', b'<html') or not body.strip():
            raise Unmeasured(f'epoch astrometry {sid}: HTML page or empty')
        open(p, 'wb').write(body)
    return parse_epoch_astrometry(open(p, 'rb').read())


def parse_epoch_astrometry(body):
    """VOTable bytes (or a zip holding one) -> list of row dicts."""
    import zipfile
    from astropy.io.votable import parse
    if body[:2] == b'PK':
        z = zipfile.ZipFile(io.BytesIO(body)); body = z.read(z.namelist()[0])
    vt = parse(io.BytesIO(body))
    rows = []
    for tab in vt.iter_tables():
        t = tab.to_table()
        need = {'obs_time_tcb', 'centroid_pos_al', 'centroid_pos_error_al', 'used_by_agis_al', 'scan_pos_angle', 'parallax_factor_al'}
        if not need <= set(t.colnames):
            continue
        for r in t:
            rows.append({k: (np.ma.filled(r[k], np.nan) if hasattr(r[k], 'mask') else r[k]) for k in t.colnames})
    if not rows:
        raise Unmeasured('epoch astrometry: no table with the needed columns')
    return rows


def cmd_gb5(a):
    import bh_gb5 as G5
    log = Log(a.out); cache = os.path.join(a.out, 'epoch_astrometry'); os.makedirs(cache, exist_ok=True)
    d = pd.read_csv(os.path.join(a.out, 'scored.csv'))
    if a.ids == 'survivors':
        t = pd.read_csv(os.path.join(a.out, 'tiers.csv')); ids = list(t[t.tier != 'Ruled out'].source_id)
        rec = pd.read_csv(os.path.join(a.out, 'recovery.csv'))
        ids += [int(x) for x in rec[(rec.expected == 'must pass') & rec.dr4_id.notna()].dr4_id]
    elif a.ids == 'control':        # prereg null_run: 300 orbits with fM 0.3-1, random draw, seed 20261202
        pool = d[(d.fM > 0.3) & (d.fM < 1.0)].sort_values('source_id')
        ids = list(pool.sample(n=min(300, len(pool)), random_state=20261202).source_id)
    else:
        ids = [int(x) for x in a.ids.split(',')]
    ids = list(dict.fromkeys(int(i) for i in ids))          # unique, order kept
    tag = a.ids if a.ids in ('survivors', 'control') else 'list'
    if a.shard:                                   # e.g. 2/4: this session takes every 4th star starting at the 2nd
        k, n = (int(x) for x in a.shard.split('/')); ids = ids[k - 1::n]; tag += f'_shard{k}of{n}'
    outp = os.path.join(a.out, f'gb5_{tag}.jsonl')
    done = {json.loads(l)['source_id'] for l in open(outp)} if os.path.exists(outp) else set()
    log(f'GB5: {len(ids)} stars ({len(done)} already done), {a.processes} processes')
    for sid in ids:
        if sid in done:
            continue
        t0 = time.time()
        try:
            rows = a.loader(sid) if hasattr(a, 'loader') else fetch_epoch_astrometry(sid, a.release, cache, log)
            dd = G5.transits_from_epoch_astrometry(rows)
            if len(dd['t']) < 20:
                raise Unmeasured(f'only {len(dd["t"])} usable transits')
            rf = G5.refit(dd, n_shuffle=200, processes=a.processes)
            rec = dict(source_id=int(sid), status='measured', seconds=round(time.time() - t0), **{k: (float(v) if np.ndim(v) == 0 else None)
                       for k, v in rf.items() if isinstance(v, (int, float, np.floating, np.integer))})
        except Unmeasured as e:
            rec = dict(source_id=int(sid), status='unmeasured', reason=str(e))
        except Exception as e:
            rec = dict(source_id=int(sid), status='unmeasured', reason=f'{type(e).__name__}: {e}')
        with open(outp, 'a') as fh:
            fh.write(json.dumps(rec) + '\n')
        log(f'GB5 {sid}: {rec["status"]} {rec.get("seconds", "")}s')
    if a.ids == 'survivors':        # re-tier with the refits; alert on anything that reaches Vetted
        refits = {}
        for l in open(outp):
            r = json.loads(l)
            if r['status'] == 'measured':
                refits[r['source_id']] = {k: r.get(k) for k in ('period', 'period_err', 'fM_lo2s', 'dchi2', 'shuffle_max_dchi2',
                                                                'n_shuffle', 'jackknife_min_fM_lo2s')}
        c = pd.read_csv(os.path.join(a.out, 'cheap.csv')); ex = pd.read_csv(os.path.join(a.out, 'extra.csv'))
        nbs = {int(r.source_id): (None if pd.isna(r.nb_bright_within_2as) else bool(r.nb_bright_within_2as)) for _, r in ex.iterrows()}
        t2 = run_tiers(d, c, ex.drop(columns=['nb_bright_within_2as']), nbs, refits)
        t2.to_csv(os.path.join(a.out, 'tiers_after_gb5.csv'), index=False)
        rec = pd.read_csv(os.path.join(a.out, 'recovery.csv')); known = set(rec.dr4_id.dropna().astype('int64'))
        ctrl = os.path.exists(os.path.join(a.out, 'GB5_CONTROL.md'))
        for _, r in t2[(t2.tier == 'Vetted') & ~t2.source_id.isin(known)].iterrows():
            alert(a.out, log, 'candidate', f'{r.source_id}: passes every gate including our own refit (GB5). ' +
                  ('Vetted. Next: expensive checks, literature, then Derek (Zenodo-worthy?).' if ctrl else
                   'Called Vetted only once the 300-orbit control summary is in (not yet run).'),
                  source_id=int(r.source_id), tier='Vetted' if ctrl else 'Vetted pending control')
    return 0


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, c - h), min(1.0, c + h))


def cmd_control_summary(a):
    """prereg null_run report: of the 300 control orbits (fM 0.3-1 Msun, ordinary binaries), how many would pass GB5
    with the same code and settings. Reads every gb5_control*.jsonl (all shards). Unmeasured ones are counted apart."""
    import glob
    d = pd.read_csv(os.path.join(a.out, 'scored.csv')).set_index('source_id')
    recs = {}
    for f in sorted(glob.glob(os.path.join(a.out, 'gb5_control*.jsonl'))):
        for l in open(f):
            r = json.loads(l); recs[r['source_id']] = r
    meas = [r for r in recs.values() if r['status'] == 'measured']
    npass = 0
    for r in meas:
        s = dict(period=d.loc[r['source_id'], 'period'], period_error=d.loc[r['source_id'], 'period_error'],
                 refit={k: r.get(k) for k in ('period', 'period_err', 'fM_lo2s', 'dchi2', 'shuffle_max_dchi2', 'n_shuffle',
                                              'jackknife_min_fM_lo2s')})
        npass += dict((g, st) for g, st, _ in B.gates(s))['GB5 own refit holds'] == 'pass'
    lo, hi = wilson(npass, len(meas))
    txt = (f'GB5 control (prereg null run): {npass} of {len(meas)} ordinary-binary control orbits pass GB5 '
           f'(95% range {lo:.1%}-{hi:.1%}); {len(recs) - len(meas)} unmeasured; {len(recs)} of 300 attempted.')
    if npass == 0 and len(meas):
        txt += f' Zero passes: under {3 / len(meas):.1%} (rule of three).'
    print(txt); open(os.path.join(a.out, 'GB5_CONTROL.md'), 'w').write(txt + '\n')
    return 0


# ---------------------------------------------------------------- selftest
def cmd_selftest(a):
    """1) DR3 rehearsal reproduced from the saved DR3 download: same fM bounds, same 7 known-answer tiers.
    2) Halt logic goes red: a must-pass star removed -> 'halt' alert, no candidate alerts.
    3) Fail-closed: neighbour query with no answer -> GB6 unmeasured, never pass."""
    reh = os.path.join(ROOT, 'blackholes', 'dr3_rehearsal')
    raw = pd.read_csv(os.path.join(reh, 'dr3_orbits_fM_gt_0.3.csv'))
    old = pd.read_csv(os.path.join(reh, 'dr3_orbits_fM_gt_0.3_scored.csv'))
    new = score(raw)
    assert np.allclose(new.fM_lo2s, old.fM_lo2s, equal_nan=True), 'fM lower bounds differ from the DR3 rehearsal'
    assert np.allclose(new.a0_err, old.a0_err, equal_nan=True), 'a0 errors differ from the DR3 rehearsal'
    c = cheap(new)
    assert set(c[c.cheap_pass].source_id) == {4373465352415301632, 5870569352746779008}, c[c.cheap_pass]
    print('selftest 1: DR3 scoring identical to the 28 Nov rehearsal; only BH1 and BH2 pass GB0-GB2: OK')
    # 3) fail-closed neighbour answer
    class Dead:
        pass
    r = new[new.source_id == 4373465352415301632].iloc[0].to_dict()
    s = star_dict(r, {'lum_flame': 1.0, 'mass_flame_lower': 0.8, 'evolstage_flame': 300, 'ipd_frac_multi_peak': 0}, None)
    st = {g.split()[0]: x for g, x, _ in B.gates(s)}
    assert st['GB6'] == 'unmeasured', st
    s = star_dict(r, {'lum_flame': np.nan, 'ipd_frac_multi_peak': 0}, False)
    assert {g.split()[0]: x for g, x, _ in B.gates(s)}['GB3'] == 'unmeasured'
    print('selftest 3: missing neighbour answer -> GB6 unmeasured; missing FLAME -> GB3 unmeasured: OK')
    print('selftest 2 (halt / alert logic) runs in make_standin.py rehearsal mode')
    return 0


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('run'); r.add_argument('--release', default='dr4', choices=list(TABLES)); r.add_argument('--out', required=True)
    r.add_argument('--source', default='tap'); r.add_argument('--mirrors', default=os.path.join(ROOT, 'mirror_status.json'))
    g = sp.add_parser('gb5'); g.add_argument('--release', default='dr4'); g.add_argument('--out', required=True)
    g.add_argument('--ids', default='survivors'); g.add_argument('--processes', type=int, default=4)
    g.add_argument('--shard', default='', help='k/n: run only every n-th star from the k-th (parallel sessions)')
    cs = sp.add_parser('control-summary'); cs.add_argument('--out', required=True)
    sp.add_parser('selftest')
    a = ap.parse_args()
    if a.cmd == 'run' and a.release == 'dr3' and a.mirrors == os.path.join(ROOT, 'mirror_status.json'):
        a.mirrors = None                      # DR3 rehearsal: mirror_status.json is about DR4
    sys.exit({'run': cmd_run, 'gb5': cmd_gb5, 'selftest': cmd_selftest, 'control-summary': cmd_control_summary}[a.cmd](a))


if __name__ == '__main__':
    main()
