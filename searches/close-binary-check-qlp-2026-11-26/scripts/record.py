import sys, json, numpy as np
sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
C=json.load(open('coherence.json')); L=json.load(open('lcan.json')); X=json.load(open('xmatch_cache.json'))
def circstd(deg):
    a=np.radians(deg); R=np.hypot(np.mean(np.cos(a)),np.mean(np.sin(a))); return float(np.degrees(np.sqrt(-2*np.log(R))))
summ={}
for t in C:
    rows=np.array(C[t]['per_sector']); good=rows[:,4]<5  # phase error < 5 deg
    s=dict(halfP=C[t]['halfP'],P=L[t]['P'],phase_circstd_deg=circstd(rows[:,3]),phase_circstd_good_deg=circstd(rows[good,3]) if good.sum()>2 else None,
           n_sectors=len(rows),amp_ppt_min=float(rows[:,2].min()*1e3),amp_ppt_max=float(rows[:,2].max()*1e3),amp_ppt_med=float(np.median(rows[:,2])*1e3),
           period_by_year=C[t]['period_by_year'],prim_over_sec=L[t]['sec_over_prim'],oe_sig=L[t]['oe_sig'],cos1_sig=abs(L[t]['cos1'])/L[t]['harm_err'])
    summ[t]=s
print(json.dumps(summ,indent=1))
json.dump(summ,open('summary.json','w'),indent=1)
run=vd.Run(sample='close-binary-check-qlp',code_version='close-binary-check-qlp-2026-11-26/scripts;model=claude-opus-5-5',threshold_version='info-only')
toi_note='TOI/CTOI lists fetched 2026-11-26T02:34Z; SPOC TCE table (cache)'
cls={233580770:('fail','Brightness wave at 0.3716 d, equal dips at 0.743 d (no eclipse); amplitude 6.6-11 ppt changes by sector -> most likely a fast-spinning spotted red dwarf (egg-shaped binary not excluded). Not an eclipsing binary.'),
     233075746:('fail','Already listed in VSX as BY Dra spotted variable ZTF J180508.24+635337.3, P=0.8322 d; TESS phase drifts through 360 deg and amplitude 1-6 ppt: starspots.'),
     353873238:('fail','Weak (0.65 ppt) brightness wave at 0.4808 d, equal dips at 0.96 d; no eclipse; most likely starspots (low-mass companion egg-shape not excluded).')}
for t,s in summ.items():
    T=int(t); sid='P=%.5fd'%s['P']
    run.add(T,'novelty.spoc_tce','pass',value=0,threshold='no TCE',reason='no SPOC TCE for this star',signal_id=sid)
    run.add(T,'novelty.known_object','pass' if T!=233075746 else 'fail',value=0 if T!=233075746 else 1,threshold='no TOI/CTOI/VSX entry at P, P/2 or 2P',reason=toi_note+('; VSX BY Dra P=0.8322 d' if T==233075746 else '; VSX cone 120" empty'),signal_id=sid)
    run.add(T,'novelty.literature','unmeasured',reason='ADS full-text: 0 hits for TIC id / Gaia DR3 id; SIMBAD and VizieR (ZTF, ASAS-SN, TESS-EB catalogues) unreachable (HTTP 404 via proxy) this hour',signal_id=sid)
    run.add(T,'gaia.eb_target','pass',value=0,threshold='no match',reason='not in Gaia DR3 vari_eclipsing_binary (nor vari_summary)',signal_id=sid)
    g=X[t]['gaia']; run.add(T,'gaia.ruwe','pass' if g['ruwe']<=1.4 else 'fail',value=g['ruwe'],threshold='<= 1.4')
    if T==233580770: run.add(T,'gaia.companion','fail',value=g['ruwe'],reason='Gaia DR3 nss_acceleration_astro solution (accelerating motion): an unseen companion on a long (years) orbit; RUWE 8.3')
    run.add(T,'vet.odd_even','pass' if s['oe_sig']<3 else 'fail',value=round(s['oe_sig'],2),threshold='< 3 sigma',signal_id=sid)
    run.add(T,'stellar.phase_coherence','info',value=round(s['phase_circstd_deg'],1),reason='half-period wave %.6f d; amp %.1f-%.1f ppt over %d sectors; period by year %s'%(s['halfP'],s['amp_ppt_min'],s['amp_ppt_max'],s['n_sectors'],{k:round(v,6) for k,v in s['period_by_year'].items()}),signal_id=sid)
    o,why=cls[T]; run.add(T,'verdict',o,reason='Not a new eclipsing binary: '+why,signal_id=sid)
print(run.flush(), run.run_id)
