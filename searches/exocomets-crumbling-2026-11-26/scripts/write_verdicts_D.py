"""Write the crumbling-planet search to the shared verdicts table (real, upside-down null, injections)."""
import sys, json, hashlib, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
MODEL = 'claude-opus-5-5'
h = hashlib.sha1(open('/home/user/work/exo/search_D.py', 'rb').read() + open('/home/user/work/exo/exolib.py', 'rb').read()).hexdigest()[:10]
CV = f'search_D.py+exolib.py@sha1:{h};model={MODEL}'; TV = 'crumbling_gates_v1'; CUT = 4.33
MAP = {'G0b_known': ('novelty.known_object', 'known', 'TOI/CTOI/TCE n/m<=10, 0.3%'), 'G1_secondary': ('vet.secondary', 'sec_sigma', '< 3 sigma'),
       'G1_oot': ('vet.oot_chi2', 'oot_chi2r', '< 10'), 'G2_count': ('vet.transit_count', 'n_tr', '>= 3'),
       'G3_depth': ('vet.depth_max', 'depth', '<= 0.03'), 'G4_duration': ('vet.duration', 'dur', 'dur / expected 0.25-3 (value = dur, d)'),
       'G1_single': ('vet.single_event', 'single_share', '< 0.3')}
P = pd.read_csv('D_peaks.csv')
for fn, dk in (('D_real.jsonl', 'real'), ('D_null.jsonl', 'inverted')):
    run = vd.Run(sample='crumbling-planets-kdwarfs-t11', code_version=CV, threshold_version=TV, data_kind=dk,
                 source='transit-trial searches/exocomets-crumbling-2026-11-26')
    R = [json.loads(l) for l in open(fn)]
    for r in R:
        if r.get('err') or not r.get('Smax'):
            run.add(r['tic'], 'search.screened', 'unmeasured', reason=r.get('err') or 'empty search'); continue
        run.add(r['tic'], 'search.screened', 'info', value=r['nsec'],
                reason=f"{r['nsec']} sectors, 0.33-3 d, 5 peaks; 72% of injected crumbling transits recovered; steady dips < ~700 ppm missed")
    if dk == 'real':
        for p in P[P['rank'].notna()].to_dict('records'):
            sid = f"P={p['P']:.5f}d"
            run.add(p['tic'], 'search.dip_bump_ratio', 'pass' if p['ratio'] > CUT else 'fail', value=p['ratio'], threshold=f'> {CUT}', signal_id=sid)
            if p['ratio'] <= CUT:
                continue
            for g, (test, col, thr) in MAP.items():
                out = p.get(g) if isinstance(p.get(g), str) else 'unmeasured'
                val = None if col is None else (float(p[col]) if col in p and p[col] == p[col] else None)
                if out == 'pass' and val is None and col is not None: out = 'unmeasured'
                run.add(p['tic'], test, out, value=val, threshold=thr, signal_id=sid)
            run.add(p['tic'], 'crumble.variability', 'info', value=p.get('tr_chi2r'), signal_id=sid, reason=f"class {p['class']}")
            if p['first_fail'] == 'G1_single':
                run.add(p['tic'], 'verdict', 'fail', signal_id=sid, reason='one deep single event folded at many trial periods (not a repeating dip)')
            elif p['first_fail'] == 'G1_secondary':
                run.add(p['tic'], 'verdict', 'fail', signal_id=sid, reason='secondary eclipse at phase 0.5: eclipsing binary')
    else:
        N = pd.read_csv('D_null.csv').set_index('tic')
        for t, row in N.iterrows():
            run.add(int(t), 'search.dip_bump_ratio', 'info', value=row.null_ratio, threshold=f'null max {CUT}', reason='upside-down / real S_max')
    run.flush(); print(dk, run.run_id)
I = pd.read_csv('inj_D_result.csv')
run = vd.Run(sample='crumbling-planets-kdwarfs-t11', code_version=CV, threshold_version=TV, data_kind='injected',
             source='transit-trial searches/exocomets-crumbling-2026-11-26 (inj_D.csv)')
for r in I.itertuples():
    run.add(r.tic, 'search.dip_bump_ratio', 'pass' if r.result == 'PASS' else 'fail', value=None if not r.ratio == r.ratio else r.ratio,
            threshold=f'> {CUT}', signal_id=f'P={r.P:.5f}d', reason=f'injected mean depth {r.depth_mean:.5f}: {r.result}')
run.flush(); print('injected', run.run_id)
