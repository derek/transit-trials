"""Day-one runner for Search 5 (giant planets by wobble) and Search 6 (brown dwarf companions) on Gaia DR4.
Written 2026-11-30, before DR4 exists. It only ORCHESTRATES frozen pieces; it changes no gate or number:
  gates       ../scripts/wobble_gates.py      V_GP (Search 5), V_BD (Search 6)
  own refit   ../scripts/wobble_refit.py      (calls the frozen Search 4 fitter bh_gb5.refit unchanged)
  transits    ../scripts/wobble_transits.py   (TESS transit-window label)
  plans       ../giants/prereg_gp_v1.yaml, ../browndwarfs/prereg_bd_v1.yaml, ../wobble/known_answers_v1.yaml
  hashes      ../wobble/HASHES.txt (checked at start; a changed frozen file stops the run, exit 2)
TAP access, mirror order and DR4 table names are imported from dayone_bh.py (Search 4's runner), not copied.

Plain words: one query downloads every Gaia orbit whose hidden partner could weigh less than 80 Jupiters (filtered at
the archive). Cheap tests run on all of them; star facts (brightness, colour, mass, speeds) are fetched only for the
ones left; each is then put in the planet range (< 13 Jupiter masses, Search 5) or the brown dwarf range (13-80,
Search 6), and checked for a hidden second star, Gaia speed swings and blending neighbours. Known answers must come out
right first (recovery test), or the search stops. A new star at Weak candidate or better raises an ALERT line.

Commands:
  run      --release dr4|dr3 --out DIR [--source tap|local:DIR] [--orbits CSV --side CSV (rehearsal re-use)]
  slow     --release dr4 --out DIR [--ids survivors|control|ID,..] [--shard k/n]  own refit (W6) + epoch-RV check (W4)
  transits --out DIR                  TESS transit-window check for every survivor of either search (label only)
  control-summary --out DIR           W6 null run: of 100 single stars with no orbit, how many would W6 pass
  selftest                            fail-closed checks and the frozen-file check go red on purpose
Exit codes: 0 done; 1 outage (unmeasured, nothing judged); 2 a frozen file changed; 3 recovery test failed.
"""
import argparse, datetime, hashlib, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'scripts')); sys.path.insert(0, HERE)
import wobble_gates as W                                   # noqa: E402
import dayone_bh as BH                                     # noqa: E402  (TAP helpers + table map; read only)

SEARCHES = {'gp': dict(name='Search 5, giant planets by wobble', thr=W.V_GP, prereg='giants/prereg_gp_v1.yaml', what='planet'),
            'bd': dict(name='Search 6, brown dwarf companions', thr=W.V_BD, prereg='browndwarfs/prereg_bd_v1.yaml', what='brown dwarf')}
FM_MAX = 0.02            # server-side prefilter (Msun): every companion < 80 MJ around a host >= 0.08 Msun has fM < 0.0184
SIDE = {   # column lists per release; DR4 names from the draft data model (dayone_bh.TABLES)
    'dr3': [('gaiadr3.gaia_source', ['phot_g_mean_mag', 'bp_rp', 'ruwe', 'ipd_frac_multi_peak', 'radial_velocity',
                                     'radial_velocity_error', 'rv_amplitude_robust', 'rv_nb_transits', 'rv_chisq_pvalue',
                                     'rv_renormalised_gof', 'grvs_mag', 'non_single_star']),
            ('gaiadr3.astrophysical_parameters', ['mass_flame', 'mass_flame_lower', 'mass_flame_upper', 'lum_flame',
                                                  'radius_flame', 'evolstage_flame'])],
    'dr4': [('gaiadr4.all_source_photometry', ['phot_g_mean_mag', 'bp_rp']),
            ('gaiadr4.all_source_astrometry', ['ruwe', 'ipd_frac_multi_peak']),
            ('gaiadr4.all_source_rvs', ['radial_velocity', 'radial_velocity_error', 'rv_amplitude_robust', 'rv_nb_transits',
                                        'rv_chisq_pvalue', 'rv_renormalised_gof', 'grvs_mag']),
            ('gaiadr4.ap_xp', ['mass_flame', 'mass_flame_lower', 'mass_flame_upper', 'lum_flame', 'radius_flame',
                               'evolstage_flame'])],
}
ORB_EXTRA = ['t_periastron', 't_periastron_error']
NOVELTY_DR4 = ['gaiadr4.nss_masses']          # label only (DPAC's own masses and exoplanet/low-mass flags)
FROZEN_HASHES = os.path.join(ROOT, 'wobble', 'HASHES.txt')
TIER_ORDER = ['Vetted', 'Weak candidate', 'Unconfirmed signal', 'Ruled out', 'Outside this search']


def check_frozen():
    if not os.path.exists(FROZEN_HASHES):
        return ['wobble/HASHES.txt missing (plans not frozen yet)']
    want = re.findall(r'^([0-9a-f]{64})\s+(\S+)', open(FROZEN_HASHES).read(), re.M)
    bad = []
    for h, name in want:
        p = os.path.normpath(os.path.join(ROOT, 'wobble', name))
        got = hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.exists(p) else 'missing'
        if got != h:
            bad.append(f'{name}: {got[:12]} != {h[:12]}')
    return bad


def known_answers():
    import yaml
    k = yaml.safe_load(open(os.path.join(ROOT, 'wobble', 'known_answers_v1.yaml')))
    rows = []
    for grp, exp in (('must_keep_planet', 'keep gp'), ('must_keep_brown_dwarf', 'keep bd'), ('must_not_be_candidate', 'not candidate'),
                     ('information_only', 'info')):
        for x in k.get(grp, []):
            rows.append(dict(dr3_id=int(x['dr3_id']), name=x['name'], expected=exp, published_mj=x.get('mass_mj')))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- orbits
def orbit_adql(T, extra=True, id_lo=None, id_hi=None):
    cols = ', '.join(('o.' + T['type_col'] + ' AS solution_type') if c == 'TYPE' else 'o.' + c
                     for c in BH.ORBIT_COLS + (ORB_EXTRA if extra else []))
    a0 = BH.A0_SQL.format(p='o.')
    w = (f'o.a_thiele_innes IS NOT NULL AND o.parallax > 0 AND o.period > 0 AND '
         f'POWER({a0} / o.parallax, 3) / POWER(o.period/365.25, 2) < {FM_MAX}')
    if id_lo is not None:
        w += f' AND o.source_id >= {id_lo} AND o.source_id < {id_hi}'
    return f'SELECT {cols} FROM {T["orbit"]} AS o WHERE {w}'


def stage_orbits(a, T, src, log):
    if a.orbits:
        o = pd.read_csv(a.orbits); log(f'orbits from {a.orbits} (rehearsal re-use)')
    elif isinstance(src, BH.Local):
        o = src.table(T['orbit']).rename(columns={T['type_col']: 'solution_type'})
        o = o[o.a_thiele_innes.notna() & (o.parallax > 0) & (o.period > 0)].copy()
        a0 = W.a0_from_ti(o.a_thiele_innes, o.b_thiele_innes, o.f_thiele_innes, o.g_thiele_innes)
        o = o[(a0 / o.parallax) ** 3 / (o.period / 365.25) ** 2 < FM_MAX]
    else:
        maxrec = 2_000_000
        try:
            o, mirror = BH.query_any(src, orbit_adql(T), maxrec, log, f'orbit table (fM < {FM_MAX})')
        except BH.Unmeasured as e:
            log(f'with t_periastron failed ({e}); retrying without (transit windows will be unmeasured)')
            o, mirror = BH.query_any(src, orbit_adql(T, extra=False), maxrec, log, f'orbit table (fM < {FM_MAX})')
        if len(o) >= maxrec:
            log('orbit query hit MAXREC: splitting into 16 source_id ranges')
            edges = np.linspace(0, 2 ** 63, 17).astype(object)
            parts = [BH.query_any([mirror], orbit_adql(T, True, int(edges[i]), int(edges[i + 1])), maxrec, log, f'orbit part {i}')[0]
                     for i in range(16)]
            if any(len(p) >= maxrec for p in parts):
                raise BH.Unmeasured('orbit table still truncated after splitting')
            o = pd.concat(parts)
    o.columns = [c.lower() for c in o.columns]
    if 'solution_type' not in o and 'nss_solution_type' in o:
        o = o.rename(columns={'nss_solution_type': 'solution_type'})
    if not len(o):
        raise BH.Unmeasured('orbit table empty')
    o.to_csv(os.path.join(a.out, 'orbits.csv'), index=False)
    log(f'orbits: {len(o)} solutions with fM < {FM_MAX} Msun; by type: ' +
        ', '.join(f'{k} {v}' for k, v in o.solution_type.value_counts().items()))
    return o


def a0_col(o):
    """Photocentre semi-major axis a0 (mas) from the Thiele-Innes elements. Its error is a0/significance (DPAC, full covariance)."""
    o = o.copy()
    o['a0'] = W.a0_from_ti(o.a_thiele_innes, o.b_thiele_innes, o.f_thiele_innes, o.g_thiele_innes)
    return o


def cheap(o, release):
    """W0 and W2 on every orbit (need no star facts). Same rule for both searches."""
    rows = []
    for _, r in o.iterrows():
        s = r.to_dict()
        res = {g.split()[0]: st for g, st, _ in W.gates(s, W.V_GP, release)}
        rows.append(dict(source_id=int(r.source_id), W0=res['W0'], W2=res['W2']))
    c = pd.DataFrame(rows); c['cheap_pass'] = (c.W0 == 'pass') & (c.W2 == 'pass')
    return c


# ---------------------------------------------------------------- star facts
def fetch_side(release, src, ids, log):
    ids = sorted(set(int(i) for i in ids)); out = pd.DataFrame({'source_id': ids})
    if not ids:
        return out
    for tab, cols in SIDE[release]:
        try:
            if isinstance(src, BH.Local):
                t = src.table(tab); part = t[t.source_id.isin(ids)][['source_id'] + [c for c in cols if c in t]]
            else:
                chunks = [ids[i:i + 1000] for i in range(0, len(ids), 1000)]
                def one(ch):
                    q = f'SELECT source_id, {", ".join(cols)} FROM {tab} WHERE source_id IN ({BH.ids_sql(ch)})'
                    return BH.query_any(src, q, 10000, log, f'{tab} ({len(ch)} ids)')[0]
                with ThreadPoolExecutor(4) as ex:
                    part = pd.concat(list(ex.map(one, chunks)))
                part.columns = [c.lower() for c in part.columns]
            out = out.merge(part.drop_duplicates('source_id'), on='source_id', how='left')
        except BH.Unmeasured as e:
            log(f'side table {tab} unmeasured: {e}')            # its columns stay NaN -> gates unmeasured, never pass
    return out


def sb2_flags(release, src, ids, log):
    """True if Gaia lists an SB2 solution for the star; False if checked and none; None if not checked."""
    ids = sorted(set(int(i) for i in ids))
    if not ids:
        return {}
    T = BH.TABLES[release]
    try:
        if isinstance(src, BH.Local):
            t = src.table(T['orbit']).rename(columns={T['type_col']: 'solution_type'})
            t = t[t.source_id.isin(ids)]
        else:
            parts = []
            for i in range(0, len(ids), 1000):
                q = (f"SELECT source_id, {T['type_col']} AS solution_type FROM {T['orbit']} "
                     f"WHERE source_id IN ({BH.ids_sql(ids[i:i + 1000])})")
                parts.append(BH.query_any(src, q, 20000, log, 'SB2 check')[0])
            t = pd.concat(parts); t.columns = [c.lower() for c in t.columns]
        sb2 = set(int(x) for x in t[t.solution_type.astype(str).str.contains('SB2')].source_id)
        return {i: (i in sb2) for i in ids}
    except BH.Unmeasured as e:
        log(f'SB2 check unmeasured: {e}')
        return {i: None for i in ids}


MASS_CACHE = {}


def star(r, side, sb2, nb, thr):
    s = dict(r)
    for k, v in (side or {}).items():
        if k not in s or pd.isna(s.get(k)):
            s[k] = v
    s['MG'] = s.get('phot_g_mean_mag', np.nan) + 5 * np.log10(r['parallax'] / 100) if r['parallax'] > 0 else np.nan
    key = (int(r['source_id']), r.get('solution_type'), float(r['period']), thr['m1_relerr_table'], thr['m1_relerr_floor'], thr['n_draws'])
    if key not in MASS_CACHE:                     # same draws whatever the neighbour / refit facts: compute once
        MASS_CACHE[key] = W.mass_posterior(s, thr)
    s['mass'] = dict(MASS_CACHE[key])       # W0 uses the orbit-level Monte Carlo a0 error
    s['sb2'] = sb2
    s['nb_bright_within_2as'] = nb if nb in (True, False) else None
    return s


def tier_table(o, c, side, sb2, nbs, release, refits=None, rvp=None):
    sd = side.set_index('source_id') if len(side) else pd.DataFrame()
    rows = []
    keep = set(c[c.cheap_pass].source_id)
    for _, r in o[o.source_id.isin(keep)].iterrows():  # noqa
        sid = int(r.source_id)
        for key, S in SEARCHES.items():
            s = star(r.to_dict(), sd.loc[sid].to_dict() if sid in sd.index else {}, sb2.get(sid), nbs.get(sid), S['thr'])
            if refits and sid in refits:
                s['refit'] = dict(refits[sid]); m1 = s['mass'].get('m1', np.nan)
                fM = W._n(s['refit'].get('fM'))
                s['refit']['m2_med_mj'] = float(W.solve_m2(np.array([fM]), m1)[0] * W.MJ_PER_MSUN) if np.isfinite(fM) and np.isfinite(m1) else np.nan
            if rvp and sid in rvp:
                s['rv_epoch_p'] = rvp[sid]
            res = W.gates(s, S['thr'], release)
            m = s['mass']
            rows.append(dict(search=key, source_id=sid, ra=r.ra, dec=r.dec, tier=W.tier(res), m2_mj=m.get('med'), m2_lo2s=m.get('lo2s'),
                             m2_hi2s=m.get('hi2s'), m1=m.get('m1'), m1_src=m.get('m1_src'), inc_deg=m.get('inc_deg'),
                             period=r.period, e=r.eccentricity, G=s.get('phot_g_mean_mag'), bp_rp=s.get('bp_rp'), MG=s.get('MG'),
                             dist_pc=1000 / r.parallax, ruwe=s.get('ruwe'), solution_type=r.solution_type,
                             **{g.split()[0]: st for g, st, _ in res},
                             **{g.split()[0] + '_val': (v if not isinstance(v, str) else np.nan) for g, _, v in res}))
    return pd.DataFrame(rows)


RANK = {'Vetted': 0, 'Weak candidate': 1, 'Unconfirmed signal': 2, 'Ruled out': 3, 'Outside this search': 4}


def best_per_star(t):
    """Several Gaia solutions for one star: the star's tier is the best any solution reaches (prereg `sample`)."""
    if not len(t):
        return t
    return (t.assign(_r=t.tier.map(RANK)).sort_values(['search', 'source_id', '_r'])
             .drop_duplicates(['search', 'source_id']).drop(columns='_r'))


def recovery(tiers, c, known, idmap):
    rows = []
    t = best_per_star(tiers).set_index(['search', 'source_id']) if len(tiers) else None
    cset = c.set_index('source_id')
    for _, k in known.iterrows():
        sid = idmap.get(int(k.dr3_id))
        res = {}
        for key in SEARCHES:
            if sid is None:
                res[key] = 'no unique DR4 match'
            elif sid not in cset.index:
                res[key] = 'absent (no orbit with fM < 0.02)'
            elif t is not None and (key, sid) in t.index:
                res[key] = t.loc[(key, sid), 'tier']
            else:
                res[key] = 'Ruled out (W0/W2)'
        if k.expected in ('keep gp', 'keep bd'):
            key = k.expected.split()[1]
            ok = res[key] in ('Vetted', 'Weak candidate', 'Unconfirmed signal')
        elif k.expected == 'not candidate':
            ok = all(not v.startswith(('Vetted', 'Weak')) for v in res.values())
        else:
            ok = True
        rows.append(dict(dr3_id=int(k.dr3_id), dr4_id=sid, name=k['name'], expected=k.expected, published_mj=k.published_mj,
                         gp=res['gp'], bd=res['bd'], ok=ok))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- novelty labels (never gates)
def novelty(release, src, tiers, idmap_rev, log):
    lab = {}
    ps = pd.read_csv(os.path.join(ROOT, 'data', 'pscomppars.csv'))
    ps['dr3'] = pd.to_numeric(ps.gaia_dr3_id.astype(str).str.extract(r'(\d{6,})')[0], errors='coerce')
    toi = pd.read_csv(os.path.join(ROOT, 'data', 'toi.csv'))
    from astropy.coordinates import SkyCoord
    import astropy.units as u
    tc = SkyCoord(toi.RA.values, toi.Dec.values, unit=(u.hourangle, u.deg))
    surv = tiers[~tiers.tier.isin(['Ruled out', 'Outside this search'])]
    if release == 'dr4' and len(surv):           # DR4 -> DR3 ids for the survivors (probable_match, exactly one)
        try:
            ids = list(surv.source_id.unique()); t = []
            for i in range(0, len(ids), 1000):
                q = (f"SELECT source_id, dr3_source_id, probable_match FROM {BH.TABLES['dr4']['neigh']} "
                     f"WHERE source_id IN ({BH.ids_sql(ids[i:i + 1000])})")
                t.append(BH.query_any(src, q, 20000, log, 'dr3_neighbourhood (survivors)')[0])
            t = pd.concat(t); t.columns = [c.lower() for c in t.columns]
            t = t[t.probable_match.astype(str).str.lower().isin(['true', '1', 't'])]
            one = t.groupby('source_id').dr3_source_id.agg(lambda x: int(x.iloc[0]) if len(x) == 1 else None)
            for k, v in one.items():
                if v is not None:
                    idmap_rev.setdefault(int(k), int(v))
        except Exception as e:
            log(f'survivor DR3 match unmeasured: {e}')
    dr3o = pd.read_csv(os.path.join(ROOT, 'wobble_dr3_rehearsal', 'dr3_orbits_fM_lt_0.02.csv'), usecols=['source_id'])
    dr3set = set(dr3o.source_id.astype('int64'))
    for sid, ra, dec in surv.drop_duplicates('source_id')[['source_id', 'ra', 'dec']].itertuples(index=False):
        dr3 = idmap_rev.get(int(sid), int(sid) if release == 'dr3' else None)
        near = ps[(np.abs(ps.dec - dec) < 0.01) & (np.abs((ps.ra - ra + 180) % 360 - 180) * np.cos(np.radians(dec)) < 0.01)]
        near = near[np.hypot((near.ra - ra) * np.cos(np.radians(dec)), near.dec - dec) * 3600 < 5.0]
        k = pd.concat([ps[ps.dr3 == dr3] if dr3 else ps.iloc[0:0], near]).drop_duplicates('pl_name')   # by id, or within 5"
        sep = tc.separation(SkyCoord(ra, dec, unit='deg')).arcsec
        tois = toi[sep < 5.0]
        lab[int(sid)] = dict(dr3_id=dr3, known_planet_host=bool(len(k)),
                             dr3_had_lowmass_orbit=(dr3 in dr3set) if (dr3 and release == 'dr4') else None,
                             known_names='; '.join(f'{n} ({p:.0f} d, {m} MJ)' for n, p, m in zip(k.pl_name, k.pl_orbper, k.pl_bmassj)),
                             toi=';'.join(str(x) for x in tois.TOI) if len(tois) else '')
    if release == 'dr4' and len(surv):
        for tab in NOVELTY_DR4:                 # DPAC's own masses / flags, label only; columns not final -> keep all
            try:
                ids = BH.ids_sql(surv.source_id.unique())
                t, _ = BH.query_any(src, f'SELECT * FROM {tab} WHERE source_id IN ({ids})', 20000, log, tab)
                t.columns = [c.lower() for c in t.columns]
                t.to_csv(os.path.join(OUT[0], tab.split('.')[-1] + '_survivors.csv'), index=False)
                for i in lab:
                    lab[i][tab.split('.')[-1]] = bool((t.source_id == i).any())
            except Exception as e:
                log(f'novelty {tab}: unmeasured ({e})')
                for i in lab:
                    lab[i][tab.split('.')[-1]] = None
    return lab


OUT = ['']


# ---------------------------------------------------------------- report
def md(df):
    f = lambda v: f'{v:.3g}' if isinstance(v, (float, np.floating)) else str(v)
    return '\n'.join(['| ' + ' | '.join(map(str, df.columns)) + ' |', '|' + '---|' * len(df.columns)] +
                     ['| ' + ' | '.join(f(v) for v in r) + ' |' for r in df.itertuples(index=False)])


def report(a, o, c, tiers, rec, halted, timings, lab):
    for key, S in SEARCHES.items():
        t = tiers[tiers.search == key]
        known = set(rec.dr4_id.dropna().astype('int64')) if len(rec) else set()
        tn = t[~t.source_id.isin(known)]
        counts = tn.tier.value_counts().to_dict()
        L = [f'# {S["name"]}: day-one result ({a.release.upper()}, {BH.now()})', '']
        if halted:
            L += ['**Result: the search stopped at the recovery test, as the frozen plan requires.** A known answer came out '
                  'wrong, so no star from this run is reported as a candidate. Details below.', '']
        else:
            L += [f'**Result: {counts.get("Vetted", 0) + counts.get("Weak candidate", 0)} new star(s) reached Weak candidate or '
                  f'better in the {S["what"]} range; {counts.get("Unconfirmed signal", 0)} unconfirmed signal(s); the recovery '
                  'test passed.** Every one still needs our own refit of the Gaia positions (W6), the transit-window check, '
                  f'the expensive checks and the literature look-up. "{S["what"]} candidate" only, never confirmed.', '']
        L += ['## Funnel', '', '| Step | Stars |', '|---|---|',
              f'| Orbits with fM < {FM_MAX} Msun (server-side cut, both searches) | {len(o)} |',
              f'| Pass W0 orbit quality | {int((c.W0 == "pass").sum())} |',
              f'| Pass W0 + W2 (cheap gates) | {int(c.cheap_pass.sum())} |',
              f'| Mass in this search\'s range (W1) | {int((t.W1 == "pass").sum())} |'] + \
             [f'| Tier (known answers left out): {x} | {counts.get(x, 0)} |' for x in TIER_ORDER] + ['']
        L += ['## Recovery test (known answers, both searches)', '', md(rec) if len(rec) else '(none)', '']
        show = tn[tn.tier.isin(['Vetted', 'Weak candidate', 'Unconfirmed signal'])].sort_values('dist_pc')
        if len(show):
            show = show.assign(known_host=[lab.get(int(s), {}).get('known_names', '') for s in show.source_id])
        cols = ['source_id', 'tier', 'm2_mj', 'm2_lo2s', 'm2_hi2s', 'period', 'e', 'G', 'bp_rp', 'dist_pc', 'm1', 'm1_src',
                'W0', 'W1b', 'W2', 'W3', 'W4', 'W5', 'W6'] + (['known_host'] if len(show) else [])
        L += ['## Stars not ruled out (nearest first)', '', md(show[cols].head(200)) if len(show) else '(none)', '']
        L += ['## Run', '', f'- Data: {a.source} ({a.release})', '- Gates: scripts/wobble_gates.py (frozen; hashes checked at start)',
              '- W6 (own refit) and epoch-RV W4 run separately (`dayone_wobble.py slow`); until then the best tier is Weak candidate.',
              '- Stage times: ' + ', '.join(f'{k} {v:.0f}s' for k, v in timings.items()), '']
        open(os.path.join(a.out, f'REPORT_{key}.md'), 'w').write('\n'.join(L))


# ---------------------------------------------------------------- run
def cmd_run(a):
    os.makedirs(a.out, exist_ok=True); log = BH.Log(a.out); timings = {}; OUT[0] = a.out
    bad = check_frozen()
    if bad and not a.unfrozen_ok:
        BH.alert(a.out, log, 'halt', 'Frozen Search 5-6 files changed (or not frozen); not running: ' + '; '.join(bad)); return 2
    log(f'frozen files: {"OK" if not bad else "NOT CHECKED (" + "; ".join(bad) + ")"}; release {a.release}; source {a.source}')
    T = BH.TABLES[a.release]
    src = BH.Local(a.source.split(':', 1)[1]) if a.source.startswith('local:') else BH.mirror_order(a.mirrors, log)
    if not isinstance(src, BH.Local) and not src and not a.orbits:
        BH.alert(a.out, log, 'outage', 'No Gaia mirror serves DR4 tables yet: Searches 5-6 not started (unmeasured).'); return 1
    t = time.time()
    try:
        o = stage_orbits(a, T, src, log)
    except BH.Unmeasured as e:
        BH.alert(a.out, log, 'outage', f'Orbit table could not be downloaded: {e} (unmeasured, nothing judged).'); return 1
    timings['orbits'] = time.time() - t; t = time.time()
    o = a0_col(o); c = cheap(o, a.release); c.to_csv(os.path.join(a.out, 'cheap.csv'), index=False)
    o.to_csv(os.path.join(a.out, 'scored.csv'), index=False); timings['cheap'] = time.time() - t; t = time.time()
    log(f'cheap gates: {int(c.cheap_pass.sum())} of {len(c)} pass W0+W2 (W0 {int((c.W0 == "pass").sum())}, W2 {int((c.W2 == "pass").sum())})')
    known = known_answers()
    if a.release == 'dr3':
        idmap = {int(i): int(i) for i in known.dr3_id}
    else:
        try:
            idmap = BH.dr4_ids_for(T, src, list(known.dr3_id), log)
        except BH.Unmeasured as e:
            log(f'known-answer id match unmeasured: {e}'); idmap = {int(i): None for i in known.dr3_id}
    want = set(c[c.cheap_pass].source_id) | {i for i in idmap.values() if i is not None and i in set(c.source_id)}
    cc = c.copy(); cc.loc[cc.source_id.isin(want), 'cheap_pass'] = True     # knowns get every gate (recovery test)
    if a.side:
        side = pd.read_csv(a.side); side = side[side.source_id.isin(want)]; log(f'side facts from {a.side} (rehearsal re-use)')
    else:
        side = fetch_side(a.release, src, want, log)
    side.to_csv(os.path.join(a.out, 'side.csv'), index=False)
    if a.release == 'dr3':
        sb2 = {i: False for i in want}          # DR3 keeps one solution per star; the orbit itself is not SB2 (checked: types)
    else:
        sb2 = sb2_flags(a.release, src, want, log)
    timings['side'] = time.time() - t; t = time.time()
    if a.no_cones:
        need_nb = set()
    else:
        t0 = tier_table(o, cc, side, sb2, {}, a.release)                 # first pass without neighbours: who needs a cone?
        need_nb = set(t0[~t0.tier.isin(['Ruled out', 'Outside this search'])].source_id) | (want - set(c[c.cheap_pass].source_id))
    rows = o[o.source_id.isin(need_nb)].merge(side[['source_id', 'phot_g_mean_mag']], on='source_id', how='left')
    log(f'neighbour cones for {len(rows)} stars')
    if a.neighbours:
        nb = pd.read_csv(a.neighbours)
        nbs = {int(r.source_id): (None if pd.isna(r.nb) else bool(r.nb)) for _, r in nb.iterrows()}
        log(f'neighbour answers from {a.neighbours} (rehearsal re-use)')
    else:
        nbs = BH.neighbours(T, src, rows, log) if not a.no_cones else {}
    pd.DataFrame([dict(source_id=k, nb=v) for k, v in nbs.items()]).to_csv(os.path.join(a.out, 'neighbours.csv'), index=False)
    pd.DataFrame([dict(source_id=k, sb2=v) for k, v in sb2.items()]).to_csv(os.path.join(a.out, 'sb2.csv'), index=False)
    timings['neighbours'] = time.time() - t; t = time.time()
    tiers_all = tier_table(o, cc, side, sb2, nbs, a.release)
    tiers_all.to_csv(os.path.join(a.out, 'tiers_all.csv'), index=False)
    rec = recovery(tiers_all, c, known, idmap); rec.to_csv(os.path.join(a.out, 'recovery.csv'), index=False)
    tiers = best_per_star(tiers_all[tiers_all.source_id.isin(c[c.cheap_pass].source_id)])
    tiers.to_csv(os.path.join(a.out, 'tiers.csv'), index=False); timings['tiers'] = time.time() - t
    bad_rec = rec[~rec.ok]
    halted = bool(len(bad_rec))
    rev = {v: k for k, v in idmap.items() if v is not None}
    lab = novelty(a.release, src, tiers, rev, log)
    pd.DataFrame([dict(source_id=k, **v) for k, v in lab.items()]).to_csv(os.path.join(a.out, 'novelty.csv'), index=False)
    report(a, o, c, tiers, rec, halted, timings, lab)
    if halted:
        BH.alert(a.out, log, 'halt', 'Searches 5-6 recovery test failed; stopped as the frozen plans say: ' +
                 '; '.join(f'{r["name"]} ({r.expected}) -> planet search {r.gp}, brown dwarf search {r.bd}' for _, r in bad_rec.iterrows()))
        return 3
    known_ids = set(rec.dr4_id.dropna().astype('int64'))
    new = tiers[tiers.tier.isin(['Vetted', 'Weak candidate']) & ~tiers.source_id.isin(known_ids)].copy()
    new['in_dr3'] = [lab.get(int(x), {}).get('dr3_had_lowmass_orbit') is True for x in new.source_id]
    new['known'] = [bool(lab.get(int(x), {}).get('known_names')) for x in new.source_id]
    new.to_csv(os.path.join(a.out, 'candidates.csv'), index=False)
    # one ALERT per star only for the 10 nearest per search that are new in DR4 (no DR3 orbit, no known companion);
    # everything else is counted in the 'done' line and listed in the reports (DR4 may give thousands)
    show = new[~new.in_dr3 & ~new.known].sort_values('dist_pc').groupby('search').head(10)
    for _, r in show.iterrows():
        L = lab.get(int(r.source_id), {})
        kn = f" Star already has known companion(s): {L['known_names']}." if L.get('known_names') else ''
        what = SEARCHES[r.search]['what']
        BH.alert(a.out, log, 'candidate', f'New {what} candidate ({r.tier}): Gaia {a.release.upper()} {r.source_id}, about '
                 f'{r.m2_mj:.1f} Jupiter masses (95% range {r.m2_lo2s:.1f}-{r.m2_hi2s:.1f}), period {r.period:.0f} d, '
                 f'{r.dist_pc:.0f} pc, G {r.G:.1f}.{kn} Not yet: own refit, TESS transit window, literature.',
                 source_id=int(r.source_id), search=r.search, tier=r.tier)
    BH.alert(a.out, log, 'done', 'Searches 5-6 first pass finished: recovery test passed; ' +
             '; '.join(f'{SEARCHES[k]["what"]} range: {int((new.search == k).sum())} at Weak candidate or better, of which '
                       f'{int(((new.search == k) & ~new.in_dr3 & ~new.known).sum())} have no DR3 orbit and no known companion'
                       for k in SEARCHES) +
             f'. Lists: {a.out}/candidates.csv; reports REPORT_gp.md, REPORT_bd.md', n_candidates=len(new))
    return 0


# ---------------------------------------------------------------- slow per-star checks: own refit (W6) + epoch RVs (W4)
EPOCH_RV_TYPES = ['EPOCH_RV', 'EPOCH_RADIAL_VELOCITY', 'RVS_EPOCH']     # DR4 DataLink name not final; first that answers wins


def fetch_epoch_rv(sid, release, cache, log):
    import urllib.parse
    for rt in EPOCH_RV_TYPES:
        p = os.path.join(cache, f'epoch_rv_{sid}_{rt}.xml')
        if not os.path.exists(p):
            url = ('https://gea.esac.esa.int/data-server/data?' + urllib.parse.urlencode(dict(
                RETRIEVAL_TYPE=rt, ID=f'Gaia {release.upper()} {sid}', RELEASE=f'Gaia {release.upper()}', FORMAT='votable',
                VALID_DATA='false', DATA_STRUCTURE='INDIVIDUAL')))
            try:
                _, body, _ = BH._http(url, timeout=300)
            except Exception:
                continue
            if not body.strip() or body.lstrip()[:5].lower() in (b'<!doc', b'<html'):
                continue
            open(p, 'wb').write(body)
        from astropy.io.votable import parse
        try:
            for tab in parse(p).iter_tables():
                t = tab.to_table()
                tc = [c for c in t.colnames if 'time' in c.lower()]
                vc = [c for c in t.colnames if c.lower() in ('radial_velocity', 'rv', 'radial_velocity_epoch')]
                ec = [c for c in t.colnames if c.lower() in ('radial_velocity_error', 'rv_error', 'radial_velocity_epoch_error')]
                if tc and vc and ec:
                    return np.asarray(t[tc[0]], float), np.asarray(t[vc[0]], float), np.asarray(t[ec[0]], float), rt
        except Exception:
            continue
    raise BH.Unmeasured('no epoch RVs from DataLink (none of ' + ', '.join(EPOCH_RV_TYPES) + ')')


def cmd_slow(a):
    import wobble_refit as R
    import bh_gb5 as G5
    log = BH.Log(a.out); cache = os.path.join(a.out, 'epoch'); os.makedirs(cache, exist_ok=True)
    o = pd.read_csv(os.path.join(a.out, 'scored.csv')); side = pd.read_csv(os.path.join(a.out, 'side.csv'))
    tiers = pd.read_csv(os.path.join(a.out, 'tiers_all.csv'))
    if a.ids == 'survivors':
        ids = list(tiers[~tiers.tier.isin(['Ruled out', 'Outside this search'])].sort_values('dist_pc').source_id.unique())
        rec = pd.read_csv(os.path.join(a.out, 'recovery.csv'))
        ids += [int(x) for x in rec[rec.expected.str.startswith('keep') & rec.dr4_id.notna()].dr4_id]
    elif a.ids == 'control':
        ids = [int(x) for x in pd.read_csv(os.path.join(a.out, 'control_ids.csv')).source_id]
    else:
        ids = [int(x) for x in a.ids.split(',')]
    ids = list(dict.fromkeys(int(i) for i in ids)); tag = a.ids if a.ids in ('survivors', 'control') else 'list'
    if a.shard:
        k, n = (int(x) for x in a.shard.split('/')); ids = ids[k - 1::n]; tag += f'_shard{k}of{n}'
    outp = os.path.join(a.out, f'slow_{tag}.jsonl')
    done = {json.loads(l)['source_id'] for l in open(outp)} if os.path.exists(outp) else set()
    m1s = tiers.drop_duplicates('source_id').set_index('source_id').m1.to_dict()
    log(f'slow checks: {len(ids)} stars ({len(done)} done), {a.processes} processes')
    for sid in ids:
        if sid in done:
            continue
        t0 = time.time(); rec = dict(source_id=int(sid))
        try:
            rows = BH.fetch_epoch_astrometry(sid, a.release, cache, log)
            dd = G5.transits_from_epoch_astrometry(rows)
            if len(dd['t']) < 20:
                raise BH.Unmeasured(f'only {len(dd["t"])} usable transits')
            rf = R.refit(dd, m1s.get(sid, np.nan) if a.ids != 'control' else 1.0, processes=a.processes)
            rec.update(refit_status='measured', **{k: float(v) for k, v in rf.items() if isinstance(v, (int, float, np.floating, np.integer))})
        except Exception as e:
            rec.update(refit_status='unmeasured', refit_reason=f'{type(e).__name__}: {str(e)[:200]}')
        if a.ids != 'control':
            try:
                tt, rv, er, rt = fetch_epoch_rv(sid, a.release, cache, log)
                s = o[o.source_id == sid].iloc[0].to_dict()
                rec.update(rv_status='measured', rv_epoch_p=W.rv_epoch_p(tt, rv, er, s), rv_type=rt, rv_n=int(np.isfinite(rv).sum()))
            except Exception as e:
                rec.update(rv_status='unmeasured', rv_reason=f'{type(e).__name__}: {str(e)[:200]}')
        rec['seconds'] = round(time.time() - t0)
        with open(outp, 'a') as fh:
            fh.write(json.dumps(rec, default=float) + '\n')
        log(f'slow {sid}: refit {rec["refit_status"]}, rv {rec.get("rv_status", "-")} ({rec["seconds"]}s)')
    if a.ids == 'survivors':
        refits, rvp = {}, {}
        for l in open(outp):
            r = json.loads(l)
            if r.get('refit_status') == 'measured':
                refits[r['source_id']] = {k: r.get(k) for k in ('period', 'period_err', 'fM', 'dchi2', 'shuffle_max_dchi2',
                                                                'n_shuffle', 'jackknife_min_fM_lo2s')}
            if r.get('rv_status') == 'measured' and r.get('rv_epoch_p') is not None and np.isfinite(r['rv_epoch_p']):
                rvp[r['source_id']] = r['rv_epoch_p']
        c = pd.read_csv(os.path.join(a.out, 'cheap.csv')); c['cheap_pass'] = c.source_id.isin(set(tiers.source_id))
        nb = pd.read_csv(os.path.join(a.out, 'neighbours.csv')) if os.path.exists(os.path.join(a.out, 'neighbours.csv')) else None
        nbs = {} if nb is None else {int(r.source_id): (None if pd.isna(r.nb) else bool(r.nb)) for _, r in nb.iterrows()}
        sbf = pd.read_csv(os.path.join(a.out, 'sb2.csv'))
        sb2 = {int(r.source_id): (None if pd.isna(r.sb2) else bool(r.sb2)) for _, r in sbf.iterrows()}
        t2 = tier_table(o, c, side, sb2, nbs, a.release, refits, rvp)
        t2.to_csv(os.path.join(a.out, 'tiers_after_slow.csv'), index=False)
        log('re-tiered with refits / epoch RVs -> tiers_after_slow.csv (Vetted needs the control summary too)')
    return 0


def cmd_control_ids(a):
    """W6 null run sample: 100 DR4 single stars (no NSS solution, RUWE < 1.4) matched in G to the survivors, seed 20261202."""
    log = BH.Log(a.out); src = BH.mirror_order(a.mirrors, log)
    tiers = pd.read_csv(os.path.join(a.out, 'tiers_all.csv'))
    g = tiers[~tiers.tier.isin(['Ruled out', 'Outside this search'])].G.dropna()
    lo, hi = (float(np.percentile(g, 5)), float(np.percentile(g, 95))) if len(g) else (8.0, 16.0)
    T = BH.TABLES[a.release]
    q = (f"SELECT TOP 2000 a.source_id FROM {T['astro']} AS a JOIN {T['phot']} AS p ON p.source_id = a.source_id "
         f"WHERE p.phot_g_mean_mag BETWEEN {lo:.2f} AND {hi:.2f} AND a.ruwe < 1.4 AND a.parallax > 5 AND a.random_index < 5000000")
    df, _ = BH.query_any(src, q, 2000, log, 'control pool')
    df.columns = [c.lower() for c in df.columns]
    o = pd.read_csv(os.path.join(a.out, 'orbits.csv'))
    pool = df[~df.source_id.isin(o.source_id)].sort_values('source_id')
    pool.sample(n=min(100, len(pool)), random_state=20261202).to_csv(os.path.join(a.out, 'control_ids.csv'), index=False)
    log(f'control: {min(100, len(pool))} single stars, G {lo:.1f}-{hi:.1f}')
    return 0


def cmd_control_summary(a):
    import glob
    recs = {}
    for f in sorted(glob.glob(os.path.join(a.out, 'slow_control*.jsonl'))):
        for l in open(f):
            r = json.loads(l); recs[r['source_id']] = r
    meas = [r for r in recs.values() if r.get('refit_status') == 'measured']
    npass = sum(1 for r in meas if r['dchi2'] > r['shuffle_max_dchi2'])       # the orbit-detection part of W6
    lo, hi = BH.wilson(npass, len(meas))
    txt = (f'W6 control (null run): {npass} of {len(meas)} single stars with no Gaia orbit show an orbit that beats all 200 '
           f'shuffled copies (95% range {lo:.1%}-{hi:.1%}); {len(recs) - len(meas)} unmeasured.')
    if npass == 0 and len(meas):
        txt += f' Zero: under {3 / len(meas):.1%} (rule of three).'
    print(txt); open(os.path.join(a.out, 'W6_CONTROL.md'), 'w').write(txt + '\n')
    return 0


# ---------------------------------------------------------------- transits (label)
def cmd_transits(a):
    import wobble_transits as X
    log = BH.Log(a.out)
    o = pd.read_csv(os.path.join(a.out, 'scored.csv')).set_index('source_id')
    side = pd.read_csv(os.path.join(a.out, 'side.csv')).set_index('source_id')
    t = pd.read_csv(os.path.join(a.out, 'tiers_all.csv'))
    t = t[~t.tier.isin(['Ruled out', 'Outside this search'])]
    now_btjd = (datetime.datetime.now(datetime.timezone.utc).timestamp() / 86400 + 2440587.5) - 2457000
    out = []
    for _, r in t.drop_duplicates('source_id').iterrows():
        sid = int(r.source_id); s = dict(o.loc[sid]); s.update({k: v for k, v in side.loc[sid].items()} if sid in side.index else {})
        s['MG'] = r.MG
        w = X.windows(s, dict(m1=r.m1, med=r.m2_mj), now_btjd)
        row = dict(source_id=sid, search=r.search, status=w['status'], reason=w.get('reason', ''))
        if w['status'] == 'measured':
            row.update(P_geo_A=w['conj']['A']['P_geo'], P_geo_B=w['conj']['B']['P_geo'])
            wins = [x for c in w['conj'].values() for x in c['windows']]
            row['n_windows'] = len(wins)
            if wins:
                try:
                    tic = X.tic_for(s['ra'], s['dec'], s.get('phot_g_mean_mag'))
                except Exception as e:
                    tic = None; log(f'{sid}: TIC look-up failed {e}')
                row['tic'] = tic
                if tic is None:
                    row['dip'] = 'unmeasured (no unique TIC)'
                else:
                    tt, ff, srcname = X.lightcurve(tic)
                    if tt is None:
                        row['dip'] = 'unmeasured (no TESS light curve)'
                    else:
                        res = [dict(X.dip_check(tt, ff, x), **x) for x in wins]
                        row['dip'] = 'LEAD' if any(z.get('lead') for z in res) else (
                            'none' if any(z['status'] == 'measured' for z in res) else 'unmeasured (no data in windows)')
                        row['windows'] = json.dumps(res, default=float)
                        if row['dip'] == 'LEAD':
                            BH.alert(a.out, log, 'candidate', f'Gaia {sid} (TIC {tic}): a dip in TESS inside a predicted transit '
                                     'window. Lead only: goes to single-dip vetting next.', source_id=sid, tic=tic)
        out.append(row)
    pd.DataFrame(out).to_csv(os.path.join(a.out, 'transits.csv'), index=False)
    log(f'transit windows: {len(out)} stars checked -> transits.csv')
    return 0


# ---------------------------------------------------------------- selftest
def cmd_selftest(a):
    import subprocess
    for f in ('test_wobble_gates.py', 'test_wobble_transits.py'):
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', f)], capture_output=True, text=True)
        print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-500:])
        if r.returncode:
            print(r.stderr[-2000:]); return 1
    bad = check_frozen()
    print('frozen files:', 'OK' if not bad else bad)
    return 0 if not bad else 2


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    r = sp.add_parser('run'); r.add_argument('--release', default='dr4', choices=list(BH.TABLES)); r.add_argument('--out', required=True)
    r.add_argument('--source', default='tap'); r.add_argument('--mirrors', default=os.path.join(ROOT, 'mirror_status.json'))
    r.add_argument('--orbits', default=''); r.add_argument('--side', default=''); r.add_argument('--neighbours', default='')
    r.add_argument('--no-cones', action='store_true', help='rehearsal only: skip neighbour cones (W5 stays unmeasured)')
    r.add_argument('--unfrozen-ok', action='store_true', help='design only, before freezing; never on release day')
    g = sp.add_parser('slow'); g.add_argument('--release', default='dr4'); g.add_argument('--out', required=True)
    g.add_argument('--ids', default='survivors'); g.add_argument('--processes', type=int, default=4); g.add_argument('--shard', default='')
    ci = sp.add_parser('control-ids'); ci.add_argument('--release', default='dr4'); ci.add_argument('--out', required=True)
    ci.add_argument('--mirrors', default=os.path.join(ROOT, 'mirror_status.json'))
    x = sp.add_parser('transits'); x.add_argument('--out', required=True)
    cs = sp.add_parser('control-summary'); cs.add_argument('--out', required=True)
    sp.add_parser('selftest')
    a = ap.parse_args()
    if a.cmd == 'run' and a.release == 'dr3' and a.mirrors == os.path.join(ROOT, 'mirror_status.json'):
        a.mirrors = None
    sys.exit({'run': cmd_run, 'slow': cmd_slow, 'transits': cmd_transits, 'control-ids': cmd_control_ids,
              'control-summary': cmd_control_summary, 'selftest': cmd_selftest}[a.cmd](a))


if __name__ == '__main__':
    main()
