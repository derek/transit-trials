"""Write the exocomet search to the shared verdicts table (real, upside-down null, injections)."""
import sys, json, hashlib, numpy as np, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
MODEL = 'claude-opus-5-5'
h = hashlib.sha1(open('/home/user/work/exo/exolib.py', 'rb').read() + open('/home/user/work/exo/search_E.py', 'rb').read()).hexdigest()[:10]
CV = f'exolib.py+search_E.py@sha1:{h};model={MODEL}'; TV = 'exocomet_gates_v1'; CUT = 52.1
MAP = {'C1_common_mode': ('single.common_mode', 'cm_p', '>= 0.01'), 'C2_coverage': ('single.coverage', 'cov_pre', '>= 60% each side'),
       'C3_edge': ('single.edge', 'edge_d', '>= 0.5 d'), 'C4_flags': ('single.quality_flags', 'desat_dt', 'no dump < 0.25 d; flags <= 10%'),
       'C5_background': ('single.background', 'bkg_z', '< 4'), 'C6_centroid': ('single.centroid', 'cen_z', '< 5'),
       'C7_sap': ('single.sap_match', 'sap_ratio', '0.5-2'), 'C8_flare': ('single.flare', 'bump_sig', '< 5'),
       'P1_depth': ('single.depth_max', 'amp', '<= 0.05'), 'S1_asymmetry': ('single.comet_asymmetry', 'dchi2_rev', '>= 9'),
       'R1_repeats': ('single.repeats', 'n_repeat', '<= 1')}
EV = pd.read_csv('E_events.csv')
LEADS = {347465421: 'known eclipsing binary V0923 Sco (VSX, 34.83 d) with SPOC TCEs',
         257582255: 'SPOC TCEs at 15.46 d: eclipsing binary already detected by NASA',
         250224347: 'SPOC TCEs at 11.88 / 8.16 d: eclipsing binary already detected by NASA'}
for kind, fn, dk in (('real', 'E_real.jsonl', 'real'), ('inverted', 'E_null.jsonl', 'inverted')):
    run = vd.Run(sample='exocomets-af-stars-150pc', code_version=CV, threshold_version=TV, data_kind=dk,
                 source='transit-trial searches/exocomets-2026-11-26')
    for l in open(fn):
        r = json.loads(l)
        if r.get('err'):
            run.add(r['tic'], 'search.screened', 'unmeasured', reason=r['err']); continue
        n = sum(1 for e in r['ev'] if e['ses'] >= 5)
        run.add(r['tic'], 'search.screened', 'info', value=len(r['secs']),
                reason=f'{len(r["secs"])} sectors searched, {n} dips with SES >= 5; completeness ~0 below 0.3% depth (injections)')
    for e in EV[EV.kind == kind].to_dict('records'):
        sid = f"t={e['t0']:.3f}"
        for g, (test, col, thr) in MAP.items():
            out = e[g] if isinstance(e[g], str) else 'unmeasured'
            run.add(e['tic'], test, out, value=e.get(col), threshold=thr, signal_id=sid)
        allpass = not isinstance(e['first_fail'], str)
        run.add(e['tic'], 'search.comet_ses', ('pass' if e['ses'] > CUT else 'fail') if allpass else 'info',
                value=e['ses'], threshold=f'> {CUT}', signal_id=sid,
                reason='' if allpass else f'failed gate {e["first_fail"]} first')
        if kind == 'real' and allpass and e['tic'] in LEADS and e['ses'] > 20:
            run.add(e['tic'], 'verdict', 'fail', signal_id=sid, reason=f'Below cutoff, and a {LEADS[e["tic"]]}; symmetric eclipse, not a comet')
    run.flush(); print(kind, run.run_id)
I = pd.read_csv('inj_E_result.csv')
run = vd.Run(sample='exocomets-af-stars-150pc', code_version=CV, threshold_version=TV, data_kind='injected',
             source='transit-trial searches/exocomets-2026-11-26 (inj_E.csv)')
for r in I.itertuples():
    run.add(r.tic, 'search.comet_ses', 'pass' if r.first_fail == 'PASS' else 'fail',
            value=None if not np.isfinite(r.ses) else r.ses, threshold=f'> {CUT}', signal_id=f't={r.t0:.3f}',
            reason=f'injected depth {r.depth:.5f}, te {r.te:.2f} d: {r.first_fail}')
run.flush(); print('injected', run.run_id)
