"""Calibration of the aperture-size gate (tools/transit/aperture.py) on TOIs with settled answers.

Stages (each resumable; raw output in ../data):
  sample   draw the stars from the ExoFOP TOI list (fixed seed): confirmed/known planets, and false positives
           whose notes say the dip is on a nearby star (NEB / off target)
  measure  per star: (a) how sharp the star's own image is against a fitted Gaussian, at several widening
           factors (no transit information used); (b) the gate's raw numbers with no cutoff applied
  choose   pick psf_sigma_scale from (a) on isolated stars; pick max_score_sigma from the planted dips on the
           DEV half so that at most 1% of on-target plants fall below the cut and at most 1% of off-target
           plants land above it; then score the held-out half and the real signals once.

  python3 calibrate.py sample|measure|choose [--procs 4] [--sectors 4]
"""
import argparse, json, os, re, sys
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DATA = os.path.join(HERE, '..', 'data')
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, '/mnt/project-files/shared-data')
SEED = 20261126
SCALES = [0.9, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3, 1.4]
CUT = 0.5                    # midway between "on target" (1) and "one pixel away" (0): fixed by design, not tuned
TARGET_RATE = 0.01
OFF_WORDS = re.compile(r'\bNEB\b|nearby EB|off[- ]target|on (?:a )?neighbo|centroid offset|on TIC', re.I)


def template():
    import yaml
    return yaml.safe_load(open(os.path.join(HERE, 'deep_tests_v3.draft.yaml')))


def sample(n_planets=40, n_off=30):
    import lccache as lc
    t = lc.toi_table()
    rng = np.random.default_rng(SEED)
    ok = (t['Period (days)'] > 0.5) & (t['Period (days)'] <= 12) & (t['Depth (ppm)'] >= 1000) & (t['TESS Mag'] <= 12.5) \
        & t['Epoch (BJD)'].notna() & t['Duration (hours)'].notna()
    pl = t[ok & t['TFOPWG Disposition'].isin(['CP', 'KP'])]
    off = t[ok & (t['TFOPWG Disposition'] == 'FP') & t['Comments'].fillna('').str.contains(OFF_WORDS)]
    rows = []
    for grp, df, n in (('planet', pl, n_planets), ('off_target', off, n_off)):
        df = df.drop_duplicates('TIC ID')
        pick = df.iloc[rng.permutation(len(df))[:n]]
        for i, (_, r) in enumerate(pick.iterrows()):
            rows.append(dict(toi=float(r['TOI']), tic=int(r['TIC ID']), group=grp, half='dev' if i % 2 == 0 else 'held_out',
                             P=float(r['Period (days)']), t0=float(r['Epoch (BJD)']) - 2457000.0, dur=float(r['Duration (hours)']) / 24,
                             depth=float(r['Depth (ppm)']) * 1e-6, tmag=float(r['TESS Mag']), disposition=r['TFOPWG Disposition'],
                             comment=str(r['Comments'])[:200]))
    json.dump(dict(fetched_utc=t.attrs.get('fetched_utc'), seed=SEED, n_pool=dict(planet=int(pl['TIC ID'].nunique()), off_target=int(off['TIC ID'].nunique())),
                   stars=rows), open(os.path.join(DATA, 'sample.json'), 'w'), indent=1)
    print(len(rows), 'stars; pools', pl['TIC ID'].nunique(), off['TIC ID'].nunique())


def one(args):
    row, nsec = args
    import pandas as pd
    import lccache as lc
    from transit import aperture, data, pixels
    out = dict(toi=row['toi'], tic=row['tic'])
    try:
        cal = template(); c = dict(cal['aperture'], psf_sigma_scale=1.0, max_score_sigma=1e9, min_snr=0.0)
        cal = dict(cal, aperture=c)
        eph = dict(kind='periodic', P=row['P'], t0=row['t0'], dur=row['dur'])
        st = data.star(row['tic']); g = st.get('gaia')
        secs = sorted(lc.sectors_observed(row['tic']))[:nsec]
        cuts = lc.tesscut(row['tic'], sectors=secs, size=c['cutout_size'])
        out['sectors_asked'] = [int(s) for s in secs]
        if not g or not cuts:
            return dict(out, error='no Gaia match or no cutouts')
        sc = pd.DataFrame(lc.gaia_cone(row['tic'], radius_arcsec=c['scene_radius_arcsec'])); sc['source_id'] = sc['source_id'].astype('int64')
        tid = int(g['source_id']); gt = float(g['phot_g_mean_mag'])
        nb = sc[(sc['source_id'] != tid) & (sc['sep_arcsec'] <= 4 * pixels.ARCSEC_PER_PIX)]
        out['isolated'] = bool((nb['phot_g_mean_mag'] - gt > 4).all()) if len(nb) else True
        scene = sc[(sc['phot_g_mean_mag'] <= c['scene_gmax']) | (sc['source_id'] == tid)]
        img = []                                   # (a) the star's own image against Gaussians of several widths
        for s, path in sorted(cuts.items()):
            S = aperture._sector(path, g, scene, tid, c, eph)
            if not isinstance(S, dict):
                continue
            x0, y0 = S['xy']; shp = S['fl'].shape[1:]
            img.append(dict(sector=int(s), image_ratio=S['image_ratio'], sigma_fit=S['psf_sigma_fit'],
                            model={str(k): aperture.share(shp, x0, y0, S['psf_sigma_fit'] * k, S['wts']['inner'])
                                   / aperture.share(shp, x0, y0, S['psf_sigma_fit'] * k, S['wts']['outer']) for k in SCALES}))
        out['image'] = img
        out['runs'] = {}                           # (b) the gate's raw numbers at each widening factor
        for k in SCALES:
            calk = dict(cal, aperture=dict(c, psf_sigma_scale=k))
            a, n, d = aperture.run(row['tic'], eph, row['depth'], st, calk, cutouts=cuts)
            keep = {x: d.get(x) for x in ('sectors_used', 'sectors_blank', 'sectors_bad_registration', 'missing_inner', 'missing_outer', 'snr',
                                          'concentration', 'concentration_on_target', 'concentration_away', 'score', 'score_sigma', 'psf_sigma_fit')}
            keep['outcome'] = a.outcome; keep['reason'] = a.reason
            keep['null'] = [dict(k=r['k'], on=r['on'], away=r['away'], outer=r['outer'], inner=r['inner']) for r in d.get('null', [])]
            out['runs'][str(k)] = keep
        return out
    except Exception as ex:
        return dict(out, error=repr(ex)[:300])


def measure(procs, nsec):
    from transit.outcome import jsonable
    S = json.load(open(os.path.join(DATA, 'sample.json')))['stars']
    path = os.path.join(DATA, 'measure.jsonl')
    done = {json.loads(l)['tic'] for l in open(path)} if os.path.exists(path) else set()
    todo = [(r, nsec) for r in S if r['tic'] not in done]
    with Pool(procs) as p, open(path, 'a') as fh:
        for i, r in enumerate(p.imap_unordered(one, todo)):
            fh.write(json.dumps(jsonable(r)) + '\n'); fh.flush()
            print(i + 1, len(todo), r['tic'], r.get('error', 'ok'), flush=True)


def choose():
    S = {r['tic']: r for r in json.load(open(os.path.join(DATA, 'sample.json')))['stars']}
    M = [json.loads(l) for l in open(os.path.join(DATA, 'measure.jsonl'))]
    res = dict(n_sample=len(S), n_measured=sum('error' not in m for m in M), errors=[dict(tic=m['tic'], error=m['error']) for m in M if 'error' in m])
    M = [m for m in M if 'error' not in m]
    # 1. widening factor: on isolated stars, the Gaussian whose in/out share matches the star's own image
    best = []
    for m in M:
        if not m.get('isolated'):
            continue
        for im in m['image']:
            if im['image_ratio'] and np.isfinite(im['image_ratio']):
                ks = np.array(SCALES); mod = np.array([im['model'][str(k)] for k in SCALES])
                if mod.min() <= im['image_ratio'] <= mod.max():
                    best.append(float(np.interp(im['image_ratio'], mod[::-1], ks[::-1])))
    scale = min(SCALES, key=lambda k: abs(k - np.median(best))) if best else None
    res['psf_sigma_scale'] = dict(chosen=scale, median=float(np.median(best)) if best else None, n_sector_images=len(best),
                                  quartiles=[float(q) for q in np.percentile(best, [25, 75])] if best else None)
    if scale is None:
        json.dump(res, open(os.path.join(DATA, 'calibration.json'), 'w'), indent=1); print('UNMEASURED: no isolated stars'); return
    rows = []
    for m in M:
        r = m['runs'][str(scale)]; s = S[m['tic']]
        row = dict(toi=m['toi'], tic=m['tic'], group=s['group'], half=s['half'], comment=s['comment'], **{k: r.get(k) for k in ('snr', 'concentration', 'concentration_on_target', 'concentration_away', 'score', 'score_sigma', 'outcome', 'reason')},
                   n_sectors=len(r.get('sectors_used') or []))
        on = np.array([n['on'] for n in r['null']], float); aw = np.array([n['away'] for n in r['null']], float)
        if r.get('score_sigma') is not None and len(on):
            span = r['concentration_on_target'] - r['concentration_away']
            row['plant_on'] = ((on - r['concentration_away']) / span).tolist(); row['plant_away'] = ((aw - r['concentration_away']) / span).tolist()
        rows.append(row)
    # 2. max_score_sigma from planted dips on the DEV half
    def rates(rs, smax, snr_min):
        use = [r for r in rs if r.get('plant_on') and r['score_sigma'] is not None and r['score_sigma'] <= smax and (r['snr'] or 0) >= snr_min]
        on = np.concatenate([r['plant_on'] for r in use]) if use else np.array([]); aw = np.concatenate([r['plant_away'] for r in use]) if use else np.array([])
        return dict(n_stars=len(use), n_plants=int(len(on)), on_below_cut=float(np.mean(on < CUT)) if len(on) else None,
                    away_above_cut=float(np.mean(aw >= CUT)) if len(aw) else None)
    MIN_SNR = 5.0
    dev = [r for r in rows if r['half'] == 'dev']; held = [r for r in rows if r['half'] == 'held_out']
    grid = [round(x, 2) for x in np.arange(0.05, 0.41, 0.01)]
    table = {str(x): rates(dev, x, MIN_SNR) for x in grid}
    okx = [x for x in grid if table[str(x)]['n_plants'] >= 100 and table[str(x)]['on_below_cut'] <= TARGET_RATE and table[str(x)]['away_above_cut'] <= TARGET_RATE]
    smax = max(okx) if okx else None
    res.update(cut=CUT, min_snr=MIN_SNR, dev_table=table, max_score_sigma=smax)
    if smax is not None:
        res['held_out_plants'] = rates(held, smax, MIN_SNR)
        def verdict(r):
            if r['score'] is None or r['score_sigma'] is None or (r['snr'] or 0) < MIN_SNR or r['score_sigma'] > smax:
                return 'unmeasured'
            return 'fail' if r['score'] < CUT else 'pass'
        for r in rows:
            r['gate'] = verdict(r)
        res['real_signals'] = {f'{g}/{h}': {v: sum(1 for r in rows if r['group'] == g and r['half'] == h and r['gate'] == v) for v in ('pass', 'fail', 'unmeasured')}
                               for g in ('planet', 'off_target') for h in ('dev', 'held_out')}
    res['stars'] = [{k: v for k, v in r.items() if k not in ('plant_on', 'plant_away')} for r in rows]
    json.dump(res, open(os.path.join(DATA, 'calibration.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ('stars', 'dev_table')}, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('stage', choices=['sample', 'measure', 'choose'])
    ap.add_argument('--procs', type=int, default=4); ap.add_argument('--sectors', type=int, default=4)
    a = ap.parse_args()
    {'sample': sample, 'measure': lambda: measure(a.procs, a.sectors), 'choose': choose}[a.stage]()
