"""Verdict rows for the third-star sweep (TTS-0074). Run from searches/TTS-0074/data."""
import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
S=pd.read_csv('etv_summary.csv'); C=pd.read_csv('ceiling_result.csv').set_index('tic'); M=pd.read_csv('sort80.csv').set_index('tic')
GS=pd.read_csv('gaia18_gaia_source.csv',dtype={'source_id':str}); AC=pd.read_csv('gaia18_nss_acceleration_astro.csv',dtype={'source_id':str})
OR=pd.read_csv('gaia18_nss_two_body_orbit.csv',dtype={'source_id':str}); s2t=json.load(open('sid2tic.json'))
run=vd.Run(sample='etv-sweep-2026-11-29', code_version='TTS-0074/scripts@2026-11-29;model=claude-opus-5-5',
           threshold_version='etv-5x-own-fakes (step 8); shortlist = score above 95th pct of sample null (410); sort rules in PROCESS_NOTES', source='searches/TTS-0074/')
for _,r in S.iterrows():
    t=int(r.tic); st=str(r.status)
    if st=='timed':
        run.add(t,'etv.period_check','info',reason=f"{r.pc_decision}: {r.pc_why}"[:300])
        run.add(t,'etv.screened','info',value=float(r.p_score) if r.p_score==r.p_score else None,reason=f"P used {r.P_used:.6f} d; {int(r.nsec)} two-minute sectors over {r.span:.0f} d")
    elif st.startswith('skipped'):
        run.add(t,'etv.screened','unmeasured',reason=st[:200])
    else:
        run.add(t,'etv.screened','unmeasured',reason=st[:200])
for t,r in C.iterrows():
    if not r.nf==r.nf: run.add(int(t),'etv.amplitude_vs_null','unmeasured',reason='no quiet room for 12 fakes'); continue
    if r.nf<6: run.add(int(t),'etv.amplitude_vs_null','unmeasured',reason=f'only {int(r.nf)} of 12 fakes timed'); continue
    run.add(int(t),'etv.amplitude_vs_null','pass' if r.ratio>=5 else 'fail',value=float(r.ratio),threshold='> 5x largest of 12 own-light-curve fakes',
            reason=f"wobble {r.p_ptp:.2f} min peak-to-peak vs largest fake {r.fake_ptp_max:.2f} min")
for t,m in M.iterrows():
    if m.get('err')==m.get('err') and isinstance(m.get('err'),str): run.add(int(t),'etv.ltte_fit','unmeasured',reason=m.err[:200]); continue
    ok=bool(m.enough and m.together!=0 and m.orbit_ok and m.phys_ok)
    why=f"P2 {m.P2:.0f}+-{m.P2_err:.0f} d, A {m.A_min:.1f} min, e {m.e:.2f}, m3min {m.m3min:.2f} (m12=2); sectors {int(m.p_nbin)}; together={m.together}"
    run.add(int(t),'etv.ltte_fit','pass' if ok else 'fail',value=float(m.P2),threshold='>=7 sectors; eclipses move together; P2 err<10% and P2<1.5x span; m3min<5 Msun',reason=why[:300])
for f in glob.glob('inject/*.json'):
    t=int(f.split('/')[-1][:-5]); x=json.load(open(f))
    ok={fr:sum(1 for y in x if y['frac']==fr and y.get('ok')) for fr in (1.0,0.5,0.25)}
    run.add(t,'etv.injection_recovery','pass' if all(v==3 for v in ok.values()) else 'fail',value=sum(ok.values()),threshold='size within 30% and period within 20% at full, half and quarter size (3 phases each)',
            reason=f"recovered full {ok[1.0]}/3, half {ok[0.5]}/3, quarter {ok[0.25]}/3")
for _,g in GS.iterrows():
    t=s2t[g.source_id]; sig=[]
    if g.ruwe==g.ruwe and g.ruwe>1.4: sig.append(f'RUWE {g.ruwe:.1f}')
    sig+= [a.nss_solution_type for _,a in AC[AC.source_id==g.source_id].iterrows()]
    sig+= [f"{o.nss_solution_type} P={o.period:.1f} d" for _,o in OR[OR.source_id==g.source_id].iterrows()]
    run.add(int(t),'gaia.companion','info',reason=('; '.join(sig) or 'no Gaia companion sign')[:250])
for f in glob.glob('pixel/pixel_*_summary.json'):
    d=json.load(open(f)); t=int(d['tic'])
    run.add(t,'pixel.host','pass' if d['best_source_is_target'] else 'fail',value=float(d['mean_offset_arcsec']),
            reason=f"best source = target; mean offset {d['mean_offset_arcsec']:.2f}+-{d['mean_offset_err_arcsec']:.2f} arcsec over {d['sectors']} sectors; runner-up dchi2 {d['runner_up_dchi2']:.0f}"[:300])
run.add(366972961,'pixel.host','unmeasured',reason='cut-out download stopped before this star')
U='Unconfirmed signal (third-star candidate; case-level third-light and pair-mass checks not done).'
final={470124714:('pass',f'New probable third star: orbit 765+-7 d, +-6.8 min; Gaia Acceleration7; on target. {U} Fit chi2r 158: more than one effect.'),
 418292424:('pass',f'HD 22220: new probable third star, orbit 1350+-4 d, +-7.7 min; RUWE 3.7; on target. {U}'),
 396486931:('pass',f'BD+81 47: new probable third star, orbit 581+-5 d, +-4.7 min; RUWE 20.6; best source = target (offset 2.8"). {U}'),
 434437489:('pass',f'V919 Cep: new probable third star, orbit 682+-11 d, +-5.5 min; both eclipses move together; known eccentric pair (apsidal motion may also act); on target. {U}'),
 270204401:('pass',f'HD 210055: new probable third star, orbit 1342+-11 d, +-3.0 min, e 0.74; RUWE 4.3; on target. {U}'),
 312230566:('pass',f'HD 228426: new probable third star, orbit 517+-5 d, +-1.4 min (6x noise, weakest); RUWE 6.8; on target. {U}'),
 427240420:('pass',f'NLTT 51361 (red dwarfs, 160 ly): new probable third star, orbit 230 d, +-1.4 min, e 0.77; RUWE 4.8; best source = target. {U}'),
 366972961:('info','Published compact-triple candidate (2024A&A...692A.247B, from Gaia); our timing gives a first orbit 1455+-11 d, +-5.3 min. Confirmation, not new.'),
 387107961:('info','Known (Czavalinga+2023 Gaia orbit 450.8+-7.0 d; 2024A&A...690A.153M); our timing alone 465+-2 d. Recovered blind.'),
 120251815:('info','Known Kepler triple (KIC 5513861; Zhang+2015, Borkovits+2016). Recovered blind.'),
 164557531:('info','Known Kepler triple candidate (KIC 10583181; Borkovits+2016, 2025). Recovered blind.'),
 164784457:('info','Known Kepler triple (KIC 9451096; Rappaport+2013 and later). Recovered blind.'),
 155894704:('info','Z Dra: published cyclic period changes. Not new.'),
 137975907:('info','KIC 3241619: in Gies+2012 Kepler timing search; orbit poorly recovered here.')}
for t,(o,why) in final.items(): run.add(t,'verdict',o,reason=why)
run.flush(); print(run.run_id)
