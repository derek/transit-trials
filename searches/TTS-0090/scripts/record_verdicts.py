"""Verdict rows for the full-frame eclipse-timing slice (TTS-0090). Run from /root/work5."""
import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
S=pd.read_csv('etv_summary.csv'); C=pd.read_csv('ceiling_result.csv').set_index('tic'); M=pd.read_csv('sort17.csv').set_index('tic')
scan=json.load(open('scan_363933313.json'))
Q=60.13
run=vd.Run(sample='etv-ffi-2026-11-30', code_version='TTS-0090/scripts@2026-11-30;model=claude-opus-5-5',
           threshold_version=f'etv-5x-own-fakes; shortlist = score above 95th pct of sample null ({Q}); TTS-0074 sort rules + 80-period re-scan',
           source='searches/TTS-0090/')
for _,r in S.iterrows():
    t=int(r.tic); st=str(r.status)
    if st=='timed':
        run.add(t,'etv.period_check','info',reason=f"{r.pc_decision}: {r.pc_why}"[:300])
        if r.p_score==r.p_score:
            run.add(t,'etv.screened','info',value=float(r.p_score),reason=f"full-frame; P used {r.P_used:.6f} d; {int(r.nsec)} sectors over {r.span:.0f} d")
        else:
            run.add(t,'etv.screened','unmeasured',reason=f"full-frame; timed but only {int(r.nsec)} sectors with eclipses (a wobble score needs 5)")
    else:
        run.add(t,'etv.screened','unmeasured',reason=('full-frame; '+st)[:200])
for t,r in C.iterrows():
    if r.nf<6: run.add(int(t),'etv.amplitude_vs_null','unmeasured',reason=f'only {int(r.nf)} of 12 fakes timed'); continue
    run.add(int(t),'etv.amplitude_vs_null','pass' if r.ratio>=5 else 'fail',value=float(r.ratio),threshold='> 5x largest of 12 own-light-curve fakes',
            reason=f"wobble {r.p_ptp:.2f} min peak-to-peak vs largest fake {r.fake_ptp_max:.2f} min")
for t,m in M.iterrows():
    ok=bool(m.enough and m.together is not False and m.together!='False' and m.orbit_ok and m.phys_ok)
    why=f"P2 {m.P2:.0f}+-{m.P2_err:.0f} d, A {m.A_min:.1f} min, e {m.e:.2f}, m3min {m.m3min:.2f} (m12=2); sectors {int(m.nsec)}; together={m.together}"
    if int(t)==363933313:
        ok=False; why+=f"; 80-period re-scan: best {scan['best_P']:.0f} d (chi2r {scan['best_chi2r']:.1f}) vs {scan['second_P']:.0f} d ({scan['second_chi2r']:.1f}): period not pinned; 7 sectors are 4 seasons"
    run.add(int(t),'etv.ltte_fit','pass' if ok else 'fail',value=float(m.P2),threshold='>=7 sectors; eclipses move together; P2 err<10% and P2<1.5x span; m3min<5 Msun; unique period valley',reason=why[:300])
x=json.load(open('inject/363933313.json')); ok={fr:sum(1 for y in x if y['frac']==fr and y.get('ok')) for fr in (1.0,0.5,0.25)}
run.add(363933313,'etv.injection_recovery','fail',value=sum(ok.values()),threshold='size within 30% and period within 20% at full, half and quarter size (3 phases each)',
        reason=f"recovered full {ok[1.0]}/3, half {ok[0.5]}/3, quarter {ok[0.25]}/3")
for t in C[(C.nf>=6)&(C.ratio>=5)].index:
    run.add(int(t),'verdict','info',reason='Lead: eclipse-timing change beyond 5x its own fakes in full-frame data, but no usable third-star orbit (too few seasons, eclipses moving apart, or period not pinned). Not a candidate. TTS-0090.')
run.flush(); print(run.run_id)
