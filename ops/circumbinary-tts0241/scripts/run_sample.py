"""Run the circumbinary search (tools/transit/circumbinary.py) over the 282 eclipsing binaries of the
2026-11-26 hunt: real light curves, the upside-down null, or one planted fake planet per star.

    python3 run_sample.py real      [--minutes 110]     # resumable: stars already in the output are skipped
    python3 run_sample.py inverted
    python3 run_sample.py injected
    python3 run_sample.py prefetch                       # download the light curves through lccache first

Output: one JSON line per star in OUT/<mode>.jsonl (OUT = $CBP_OUT or ../data): the binary as measured,
the search settings, and for each of the 8 strongest peaks the per-crossing numbers and gate outcomes
(every gate except the null cutoff C_stat, which summarize.py derives from inverted.jsonl).
"""
import sys, os, json, time, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import numpy as np, pandas as pd, yaml
from transit import data, circumbinary as cb, known
from transit.outcome import first_failure

OUT = os.environ.get('CBP_OUT', os.path.join(HERE, '..', 'data'))
STARS = os.environ.get('CBP_STARS', os.path.join(HERE, '..', 'data', 'to_hunt.csv'))   # prefiltered pool, one row a star
GATES = yaml.safe_load(open(os.path.join(HERE, 'gates_no_stat.yaml')))
NPEAKS = 8


def sample():
    """The pool, in the order the pre-filter gave (stars not on any list first). `src` is tried as spoc2min,
    then tess-spoc (full-frame SPOC), in one()."""
    c = pd.read_csv(STARS).drop_duplicates('tic')
    return [(int(r.tic), float(r.period), 'spoc2min') for r in c.itertuples()]


def plan_injection(tic, B, t):
    """One fake planet per star, drawn from the star's id so a re-run plants the same one."""
    rng = np.random.default_rng(tic)
    pmin = max(cb.PMIN_OVER_PB * B.P, 2.0) * 1.05
    pmax = min(200.0, (t[-1] - t[0]) / 2.0) * 0.95
    if not pmax > pmin * 1.2:
        return None
    P = float(np.exp(rng.uniform(np.log(pmin), np.log(pmax))))
    return dict(P=P, depth=float(np.exp(rng.uniform(np.log(3e-4), np.log(5e-3)))),
                dur_h=float(13.0 * (P / 365.25) ** (1 / 3.) * rng.uniform(0.5, 1.3)),
                t_conj=float(rng.uniform(t[0], t[0] + P)), q=float(rng.uniform(0.2, 1.0)),
                ecc_p=float(rng.uniform(0, 0.1)), omega_p=float(rng.uniform(0, 2 * np.pi)))


def one(tic, Pcat, src, mode):
    row = dict(tic=tic, P_cat=Pcat, src=src, mode=mode)
    t0 = time.time()
    try:
        if src == 'qlp':
            raise data.Unavailable('no SPOC light curve for this star (QLP only); the toolkit reads SPOC light curves')
        try:
            L = data.load(tic, src)
        except data.Unavailable:
            src = row['src'] = 'tess-spoc'           # no 2-minute curve: the full-frame SPOC curve
            L = data.load(tic, src)
        B, binfo = cb.binary_from_lightcurve(L, Pcat)
        if not binfo.get('primary_depth', 0) > cb.ECL_MIN_DEPTH:
            # no eclipse found near the catalogue period: keep the catalogue period, T0 from the fit
            binfo['note'] = 'no eclipse deeper than 500 ppm at the fitted period'
        row['binary'] = binfo
        inj = None
        if mode == 'injected':
            g = data.good(L)
            inj = plan_injection(tic, B, L['t'][g])
            if inj is None:
                row['error'] = 'unmeasured: baseline too short to plant a planet'; return row
            L, times = cb.inject(L, B, **inj)
            inj['times'] = [round(x, 4) for x in times]
            tg = L['t'][g]
            inj['n_in_data'] = int(sum(np.min(np.abs(tg - x)) < 0.05 for x in times))   # crossings that fall on data
            row['injection'] = inj
        r = cb.search(L, B, invert=(mode == 'inverted'), npeaks=NPEAKS)
        kn = known.for_star(tic)
        row.update({k: r[k] for k in ('n', 'sd', 'pmin', 'pmax', 'n_periods', 'n_swings', 'swing_step', 'eclipse_frac',
                                      'per_sector_fits')})
        g = data.good(L)
        row['n_sectors'] = int(len(np.unique(L['s'][g]))); row['span'] = float(np.ptp(L['t'][g]))
        row['known_host'] = kn.get('host'); row['known_names'] = kn.get('names'); row['lists_fetched'] = kn.get('fetched')
        peaks = []
        for p in r['peaks']:
            V = cb.vet(r['prepped'], B, p)
            ch = cb.gate(V, GATES, known=dict(host=kn.get('host'), tce_periods=kn.get('tce_periods')))
            ff = first_failure(ch)
            V['gates'] = {c.test: c.outcome for c in ch}
            V['first_fail'] = ff.test if ff else None
            V['first_fail_quality'] = next((c.test for c in ch if c.test != 'K0' and c.outcome != 'pass'), None)
            if inj is not None:
                tt = np.array(inj['times'])
                ev = np.array([e['tc'] for e in V['events']])
                V['inj_matched'] = int(len({e['passage'] for e in V['events'] if np.min(np.abs(tt - e['tc'])) < 0.3})) if len(tt) and len(ev) else 0
            peaks.append(V)
        row['peaks'] = peaks
    except data.Unavailable as e:
        row['error'] = 'unmeasured: ' + str(e)[:200]
    row['seconds'] = round(time.time() - t0, 1)
    return row


def revet(row):
    """Re-measure and re-gate the stored peaks of one star without repeating the search (the search
    output P, A, t0u, dur is kept; only circumbinary.vet and the gates are run again)."""
    if 'peaks' not in row:
        return row
    tic, mode = row['tic'], row['mode']
    L = data.load(tic, row['src'])
    b = row['binary']
    B = cb.Binary(b['P'], b['T0'], b['ecc'], b['omega'])
    inj = row.get('injection')
    if inj is not None:
        L, _ = cb.inject(L, B, **{k: inj[k] for k in ('P', 'depth', 'dur_h', 't_conj', 'q', 'ecc_p', 'omega_p')})
    prepped = cb.prep(L, B, invert=(mode == 'inverted'))
    kn = known.for_star(tic)
    peaks = []
    for p in row['peaks']:
        V = cb.vet(prepped, B, p)
        ch = cb.gate(V, GATES, known=dict(host=row.get('known_host'), tce_periods=kn.get('tce_periods')))
        ff = first_failure(ch)
        V['gates'] = {c.test: c.outcome for c in ch}
        V['first_fail'] = ff.test if ff else None
        V['first_fail_quality'] = next((c.test for c in ch if c.test != 'K0' and c.outcome != 'pass'), None)
        if inj is not None:
            tt = np.array(inj['times']); ev = np.array([e['tc'] for e in V['events']])
            V['inj_matched'] = int(len({e['passage'] for e in V['events'] if np.min(np.abs(tt - e['tc'])) < 0.3})) if len(tt) and len(ev) else 0
        peaks.append(V)
    row = dict(row); row['peaks'] = peaks; row['revetted'] = True
    return row


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, np.integer):
        return int(o)
    return o


if __name__ == '__main__':
    mode = sys.argv[1]
    minutes = float(sys.argv[sys.argv.index('--minutes') + 1]) if '--minutes' in sys.argv else 1e9
    only = [int(x) for x in sys.argv[sys.argv.index('--tics') + 1].split(',')] if '--tics' in sys.argv else None
    S = [s for s in sample() if only is None or s[0] in only]
    nshard = int(os.environ.get('NSHARD', '1')); shard = int(os.environ.get('SHARD', '0'))
    S = [s for i, s in enumerate(S) if i % nshard == shard]       # same split for every mode, so pieces line up
    if mode == 'prefetch':
        lc = data.lc
        for src in ('spoc2min', 'tess-spoc'):
            tics = [t for t, _, s in S if s == src]
            nerr = 0
            for tic, d, err in lc.lightcurves(tics, src, workers=6):
                nerr += bool(err)
            print(src, len(tics), 'stars,', nerr, 'errors', flush=True)
        sys.exit(0)
    if mode == 'revet':                       # python3 run_sample.py revet inverted|real|injected
        from multiprocessing import Pool
        import numba
        numba.set_num_threads(1)
        which = sys.argv[2]
        src_rows = [json.loads(l) for l in open(os.path.join(OUT, f'{which}.jsonl')) if l.strip()]
        with Pool(int(os.environ.get('REVET_PROCS', '2'))) as pool:
            out = pool.map(revet, src_rows, chunksize=4)
        with open(os.path.join(OUT, f'{which}_vetted.jsonl'), 'w') as fh:
            for r in out:
                fh.write(json.dumps(clean(r)) + '\n')
        print('revetted', which, len(out)); sys.exit(0)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f'{mode}-{shard:02d}.jsonl' if nshard > 1 else f'{mode}.jsonl')
    done = set()
    if os.path.exists(path):
        done = {json.loads(l)['tic'] for l in open(path) if l.strip()}
    start = time.time()
    for i, (tic, Pcat, src) in enumerate(S):
        if tic in done:
            continue
        if time.time() - start > minutes * 60:
            print('time budget reached; re-run to continue', flush=True); break
        row = one(tic, Pcat, src, mode)
        with open(path, 'a') as fh:
            fh.write(json.dumps(clean(row)) + '\n')
        print(i, tic, row.get('error') or f"{row['seconds']}s top snr {max([p['snr'] or 0 for p in row['peaks']], default=0):.1f}", flush=True)
    print('finished pass', flush=True)
