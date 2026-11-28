"""20-run TRICERATOPS score (deep_tests_v5 settings) for the four vetted cases scored earlier with
three single runs from separate scripts (28 Nov 2026):
    Scorch  TIC 177037840 (TOI-7900.01)  SPOC light curve       -> cases/TTC-0011/data/
    Pebble  TIC 235057120 (TOI-7552.01)  SPOC light curve       -> cases/TTC-0013/data/
    Dusk    TIC 384482338 (TOI-7766.01)  QLP light curve        -> cases/TTC-0021/data/
    Outpost TIC 402710280                our TESScut photometry -> cases/TTC-0022/data/

Same settings as Goliath and TIC 445886244 (vetters.triceratops with calibration/deep_tests_v5.yaml):
period, mid-time and depth from the final fit (depth = k^2), one exposure length with its own scatter
outside the transit, apertures in the last three sectors, mean and range of 20 calc_probs runs, the
FPP < 0.015 and NFPP < 0.001 rule, and any outage phrase in the tool's log makes the score unmeasured.

The TOIs go through the toolkit exactly as pipeline.deep_periodic does (data.load / QLP adapter ->
periodic.prep -> fit.fit_periodic -> pipeline._triceratops_inputs). Outpost has no NASA light curve
for most dips and a ~20-minute timing wobble, so, as in its earlier runs (searches/TTS-0010/scripts/tri.py),
it uses our own TESScut photometry (searches/TTS-0010/scripts/tcphot.py) folded on each dip's measured
mid-time (data/evfit_A_tc_no66.json) and the depth k^2 of its final fit (data/fit_A_tc.json).

Each run is appended to <work>/<tic>_runs.jsonl as it finishes, so a job killed at the 2-hour limit
resumes where it stopped (the target and apertures are rebuilt the same way).
    python3 tri20.py TIC WORKDIR  -> WORKDIR/<tic>_triceratops_20runs.json (copied into the case later)
"""
import sys, os, io, json, contextlib, warnings
warnings.filterwarnings('ignore')
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools'))
import numpy as np, yaml
from transit import data, periodic, fit as _fit, pipeline, vetters
from transit.outcome import jsonable
data.lc._usage[data.lc.ROOT] = [0, 1e18]      # skip lccache's slow shared-folder size walk (hourly-run notes)

tic, work = int(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(work, exist_ok=True); os.chdir(work)     # TRICERATOPS writes <tic>_gaia_background.csv into cwd
cal = yaml.safe_load(open(os.path.join(REPO, 'calibration/deep_tests_v5.yaml')))
ct = cal['triceratops']
N = int(ct['n_runs'])
T9 = json.load(open(os.path.join(REPO, 'searches/TTS-0009/targets.json')))
TOI = {v['tic']: v for v in T9.values()}


def toi_inputs(tic):
    tg = TOI[tic]
    if tic == 384482338:                        # no SPOC light curve: QLP through the adapter used by TTS-0041
        sys.path.insert(0, os.path.join(REPO, 'searches/TTS-0041/scripts'))
        os.environ.setdefault('TT_TOOLS', os.path.join(REPO, 'tools'))
        import qlp; qlp.install(); lcname = 'qlp'
    else:
        lcname = 'tess-spoc'
    L = data.load(tic); st = data.star(tic)
    t, f, sd, _ = periodic.prep(L, star=st)
    s = pipeline._sectors_for(L, t)
    V = dict(P=tg['P'], t0=tg['T0'], dur_h=tg['dur_h'], depth=tg['depth_ppm'] * 1e-6)
    fr = _fit.fit_periodic(t, f, s, sd, V['P'], V['t0'], V['dur_h'] / 24)
    ph, ff, err, P, depth, kw = pipeline._triceratops_inputs(t, f, s, sd, V, fr, V['depth'])
    secs = sorted(set(int(x) for x in L['s']))[-3:]
    kw['inputs'].update(light_curve=lcname, toi=tg['toi'], start_ephemeris='TOI catalogue (searches/TTS-0009/targets.json)',
                        fit=dict(P=fr['P'], t0=fr['t0'], k=fr['k'], k_e=fr['k_e'], b=fr['b'], rho=fr['rho'], n=fr['n']))
    return secs, ph, ff, err, P, depth, kw


def outpost_inputs(tic):
    d10 = os.path.join(REPO, 'searches/TTS-0010/data')
    z = np.load(os.path.expanduser(f'~/work/data/lc_{tic}_tc.npz'))
    t, f, cad = z['t'], z['f'], z['cad']
    ev = json.load(open(os.path.join(d10, 'evfit_A_tc_no66.json')))
    fr = json.load(open(os.path.join(d10, 'fit_A_tc.json')))
    P, dur = 36.33986, fr['T14_h'][1] / 24
    x = np.full(len(t), 9.0)
    for e in ev:
        w = np.abs(t - e['tc_btjd']) < 0.8; x[w] = t[w] - e['tc_btjd']
    m = np.abs(x) < 3 * dur
    texp = np.round(cad * 86400 / 10) * 10
    vals, counts = np.unique(texp[m], return_counts=True)
    use = int(vals[np.argmax(counts)])
    g = m & (texp == use)
    oot = g & (np.abs(x) > dur)
    err = float(1.4826 * np.median(np.abs(f[oot] - np.median(f[oot]))))
    depth = float(fr['k'][1]) ** 2
    secs = [93, 100, 102]
    inputs = dict(source='final fit (depth = k^2), searches/TTS-0010/data/fit_A_tc.json', light_curve='tesscut (searches/TTS-0010/scripts/tcphot.py)',
                  fold='each dip on its own measured mid-time (searches/TTS-0010/data/evfit_A_tc_no66.json)',
                  exposure_seconds=use, points_by_exposure_seconds={int(v): int(c) for v, c in zip(vals, counts)},
                  flux_err_source='scatter outside transit, this cadence', T14_h=fr['T14_h'][1])
    return secs, x[g], f[g], err, P, depth, dict(exptime=use / 86400.0, inputs=inputs)


secs, ph, ff, err, P, depth, kw = (outpost_inputs if tic == 402710280 else toi_inputs)(tic)
rec = dict(depth=float(depth), P=float(P), n_points=int(len(ph)), flux_err=float(err), sectors=secs, n_runs=N,
           parallel=bool(ct.get('parallel', False)), exptime_days=kw['exptime'], nsamples=None, **kw['inputs'])
print(json.dumps(jsonable(rec)), flush=True)

runs_path = f'{tic}_runs.jsonl'
done = [json.loads(l) for l in open(runs_path)] if os.path.exists(runs_path) else []
vetters._patch_triceratops()
import triceratops.triceratops as tr
log = io.StringIO()
top = None
with contextlib.redirect_stdout(log):
    T = tr.target(ID=tic, sectors=np.array(secs), search_radius=10)
    aps = []
    for i in range(len(T.pix_coords)):
        tx, ty = T.pix_coords[i][0]
        cx, cy = int(np.floor(tx + 0.5)), int(np.floor(ty + 0.5))
        aps.append(np.array([[cx + dx, cy + dy] for dx in range(-2, 3) for dy in range(-2, 3)
                             if np.hypot(cx + dx - tx, cy + dy - ty) < 1.5]))
    T.calc_depths(tdepth=float(depth), all_ap_pixels=aps)
sys.stderr.write(log.getvalue()[-800:] + '\n')
rec['n_sectors_obtained'] = len(T.pix_coords)
for i in range(len(done), N):
    lg = io.StringIO()
    with contextlib.redirect_stdout(lg):
        T.calc_probs(time=np.asarray(ph), flux_0=np.asarray(ff), flux_err_0=float(err), P_orb=float(P),
                     parallel=bool(ct.get('parallel', False)), exptime=kw['exptime'])
    top = T.probs.sort_values('prob', ascending=False).head(5)[['ID', 'scenario', 'prob']].values.tolist()
    row = dict(i=i, FPP=float(T.FPP), NFPP=float(T.NFPP), log=lg.getvalue()[-2000:], top=top)
    open(runs_path, 'a').write(json.dumps(jsonable(row)) + '\n')
    done.append(row)
    print(f'run {i + 1}/{N}: FPP {row["FPP"]:.4f} NFPP {row["NFPP"]:.4g}', flush=True)
    if i == N - 1:
        T.probs.to_csv(f'{tic}_probs_last_run.csv', index=False)

full_log = log.getvalue() + ''.join(r['log'] for r in done)
lab = f"FPP < {ct['validate_below']} and NFPP < {ct['nfpp_below']} validate (failing does not rule out)"
c = vetters._triceratops_result([(r['FPP'], r['NFPP']) for r in done], full_log, ct['validate_below'], ct['nfpp_below'],
                                lab, rec, top or done[-1]['top'])
out = dict(tic=tic, light_curve=rec['light_curve'], **jsonable(c.__dict__))
out['FPP'] = out.get('value'); out['NFPP'] = (out.get('extra') or {}).get('NFPP')
json.dump(out, open(f'{tic}_triceratops_20runs.json', 'w'), indent=1, default=str)
print(c)
