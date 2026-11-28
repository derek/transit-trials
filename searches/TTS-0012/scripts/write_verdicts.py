"""Write the TTV search results to the shared verdicts table (real planets, held-out noise fakes, injections)."""
import sys, os, json, hashlib, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ttvgates as G
D = '/mnt/project-files/discovery-tess-planets/ttv/data/'
cut = G.load_cutoffs()
h = hashlib.sha1(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ttvlib.py'), 'rb').read()).hexdigest()[:10]
CV = f'ttvlib.py@sha1:{h};model=claude-opus-5-5'
SAMPLE = 'ttv-tess-toi'
TV = 'ttv_gates_v1'
real = pd.read_csv(D + 'scores_real.csv'); held = pd.read_csv(D + 'scores_heldout.csv'); inj = pd.read_csv(D + 'scores_injected.csv')
NOVEL = json.load(open(D + 'novelty.json'))
def num(x):
    try:
        x = float(x); return None if np.isnan(x) else x
    except Exception: return None
thr_null = f"sin > {cut['dchi2_sin_cal']:.1f} or quad > {cut['dchi2_quad_cal']:.1f} (calibrated delta-chi2)"
run = vd.Run(sample=SAMPLE, code_version=CV, threshold_version=TV, data_kind='real', source='discovery-tess-planets/ttv/')
for _, r in real.iterrows():
    sid = f"P={num(r.P):.5f}d" if num(r.get('P')) else ''
    if r.outcome == 'unmeasured' and r.first_fail == 'T0_data' and not num(r.get('N')):
        run.add(int(r.tic), 'ttv.screened', 'unmeasured', reason=f"TOI {r.toi}: {r.reason}", signal_id=sid); continue
    run.add(int(r.tic), 'ttv.screened', 'info', value=num(r.N), reason=f"TOI {r.toi}", signal_id=sid)
    if r.first_fail == 'T0_data':
        run.add(int(r.tic), 'ttv.dchi2_vs_null', 'unmeasured', reason='fewer than 8 timed transits or 3 noise-baseline fakes', signal_id=sid); continue
    ratio = max(num(r.dchi2_sin_cal) / cut['dchi2_sin_cal'], num(r.dchi2_quad_cal) / cut['dchi2_quad_cal'])
    run.add(int(r.tic), 'ttv.dchi2_vs_null', r.T1_null, value=round(ratio, 4), threshold='> 1 (' + thr_null + ')', signal_id=sid)
    if r.T1_null != 'pass': continue
    ch = str(r.channels)
    v = num(r.amp_ratio) if 'sin' in ch else num(r.quad_ratio)
    run.add(int(r.tic), 'ttv.amplitude_vs_own_noise', r.T2_own, value=v, threshold='> 5x', signal_id=sid)
    if r.T2_own != 'pass': continue
    run.add(int(r.tic), 'ttv.spot_correlation', r.T3_spot, value=num(r.r_oc_depth), threshold='|r| < 0.5', signal_id=sid)
    if r.T3_spot != 'pass': continue
    run.add(int(r.tic), 'ttv.leave_one_sector_out', r.T4_loso if isinstance(r.T4_loso, str) else 'unmeasured',
            value=num(r.loso_min_dchi2_cal), threshold=f"> {min(cut['dchi2_sin_cal'], cut['dchi2_quad_cal']):.1f}", signal_id=sid)
    if r.outcome != 'pass': continue
    nv = NOVEL[f"{r.toi:.2f}"]
    run.add(int(r.tic), 'novelty.literature', nv['novelty'], reason=nv['reason'], signal_id=sid)
    run.add(int(r.tic), 'verdict', nv['verdict'], reason=nv['verdict_reason'], signal_id=sid)
run.flush(); print('real run', run.run_id, run.written)
for kind, df in [('control', held), ('injected', inj)]:
    rr = vd.Run(sample=SAMPLE + ('-heldout-noise' if kind == 'control' else '-injected'), code_version=CV, threshold_version=TV, data_kind=kind,
                source='discovery-tess-planets/ttv/')
    for _, x in df.iterrows():
        sid = f"phase={x.phase}" + (f";inj={x.inj_amp:.2f}min,{x.inj_per:.0f}d" if kind == 'injected' else '')
        if x.outcome == 'unmeasured':
            rr.add(int(x.tic), 'ttv.injection_recovery' if kind == 'injected' else 'ttv.dchi2_vs_null', 'unmeasured', reason=f'TOI {x.toi} fake not measurable', signal_id=sid); continue
        if kind == 'control':
            ratio = max(num(x.dchi2_sin_cal) / cut['dchi2_sin_cal'], num(x.dchi2_quad_cal) / cut['dchi2_quad_cal']) if num(x.dchi2_sin_cal) is not None else None
            rr.add(int(x.tic), 'ttv.dchi2_vs_null', 'unmeasured' if ratio is None else ('pass' if x.outcome == 'pass' else 'fail'), value=ratio,
                   threshold='> 1', reason=f'TOI {x.toi} held-out noise fake (should fail)', signal_id=sid)
        else:
            rr.add(int(x.tic), 'ttv.injection_recovery', 'pass' if x.outcome == 'pass' else 'fail', value=num(x.amp_min),
                   threshold='all main gates', reason=f'TOI {x.toi}; injected {x.inj_k}x timing error', signal_id=sid)
    rr.flush(); print(kind, rr.run_id)
