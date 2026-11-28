import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
S=pd.read_csv('etv_summary.csv'); J=pd.read_csv('etv_with_null.csv').set_index('tic')
C=pd.read_csv('ceiling_result.csv').set_index('tic'); G=pd.read_csv('gaia_shortlist.csv').set_index('tic')
run=vd.Run(sample='etv-ncvz-sband-ebs', code_version='TTS-0059/scripts@2026-11-28;model=claude-opus-5-5',
           threshold_version='etv-5x-own-fakes (step 8); shortlist = score above 95th pct of sample null', source='searches/TTS-0059/')
for _,r in S.iterrows():
    t=int(r.tic); st=str(r.status)
    if st=='timed':
        why=f"period check {r.pc_decision} ({r.pc_why}); P used {r.P_used:.6f} d"
        run.add(t,'etv.screened','info',value=float(r.p_score) if r.p_score==r.p_score else None,reason=why[:300])
    else:
        run.add(t,'etv.screened','unmeasured',reason=st[:200])
for t,r in C.iterrows():
    run.add(int(t),'etv.amplitude_vs_null','pass' if r.ratio>=5 else 'fail',value=float(r.ratio),threshold='> 5x largest of 12 own-light-curve fakes',
            reason=f"wobble {r.p_ptp:.2f} min peak-to-peak vs largest fake {r.fake_ptp_max:.2f} min")
for f in glob.glob('inject/*.json'):
    t=int(f.split('/')[-1][:-5]); x=json.load(open(f))
    ok={fr:sum(1 for y in x if y['frac']==fr and y.get('ok')) for fr in (1.0,0.5,0.25)}
    allok=all(v==3 for v in ok.values())
    run.add(t,'etv.injection_recovery','pass' if allok else 'fail',value=sum(ok.values()),threshold='size within 30% and period within 20% at full, half and quarter size (3 phases each)',
            reason=f"recovered full {ok[1.0]}/3, half {ok[0.5]}/3, quarter {ok[0.25]}/3; fail = only a curve, orbit not measurable")
for t,g in G.iterrows():
    sig=[]
    if g.ruwe==g.ruwe and g.ruwe>1.4: sig.append(f'RUWE {g.ruwe:.1f}')
    for c in ('nss_acceleration_astro','nss_two_body_orbit'):
        if isinstance(g.get(c),str) and g.get(c): sig.append(g[c])
    run.add(int(t),'gaia.companion','info',reason=('; '.join(sig) or 'no Gaia companion sign')[:250])
final={237290473:('pass','New third-star candidate: LTTE orbit 1333+-6 d, 7.7 min, m3 >= ~0.5-0.6 Msun; Gaia acceleration. Weak candidate (pixels not tested).'),
 255921197:('pass','New third-star candidate: LTTE orbit 1040+-6 d, 10.3 min, m3 >= ~1.4 Msun (should add light; unchecked); Gaia acceleration; only one eclipse type. Weak candidate.'),
 233193944:('pass','New third-star candidate in HD 160861 (known SB1 P=2.506 d): wobble +-5 min, orbit ~6-8 yr not yet covered, m3 >= ~0.4 Msun; Gaia Acceleration9, RUWE 5.9. Weak candidate.'),
 261746657:('pass','Known triple candidate (Czavalinga+2023 from Gaia DR3 399-d orbit); our TESS timing independently gives 394.2+-0.4 d. Confirmation, not new.'),
 364186087:('info','Unconfirmed signal: wobble passes 5x and injection but orbit poorly constrained (P2 1110+-83 d); Gaia acceleration.'),
 333868181:('info','Unconfirmed signal: wobble 20x noise but primary and secondary disagree; no consistent light-travel orbit (apsidal motion likely part).'),
 237069277:('info','Unconfirmed signal: real curvature, orbit longer than data.'),237944385:('info','Unconfirmed signal: real curvature, 6 sectors only; Gaia acceleration.'),
 289722957:('info','Unconfirmed signal (AK Dra): curvature; long ground-based minima record exists, not checked.'),384031569:('info','Unconfirmed signal: 7 sectors, curvature; Gaia acceleration.'),
 387901176:('info','Unconfirmed signal: curvature, orbit not measurable.'),441804888:('info','Unconfirmed signal: curvature, orbit not measurable.'),
 377307592:('info','Known: Mitnyan+2024/Borkovits+2026 NCVZ triple candidate; recovered.'),229910746:('info','Known: Mitnyan+2024/Borkovits+2026 NCVZ triple candidate; recovered.'),
 356896561:('info','Known: Mitnyan+2024/Borkovits+2026 NCVZ triple candidate; recovered.'),353854078:('info','SX Dra: published period changes (Algol); not new.'),
 219771660:('info','Timing change dominated by opposite primary/secondary motion: turning (apsidal) orbit, not a third star.'),362104293:('info','Opposite primary/secondary motion dominates: apsidal, not a clear third star.')}
for t,(o,why) in final.items(): run.add(t,'verdict',o,reason=why)
run.flush(); print(run.run_id)
