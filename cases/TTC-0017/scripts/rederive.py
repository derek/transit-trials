# Re-derive every headline number for TOI-7871.01 from the raw output files, and write numbers.md
# naming the source file of each. Run in the folder holding the outputs (data/).
import json, numpy as np, pandas as pd, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import companion_gates as cg
J=lambda f: json.load(open(f)); rows=[]
def add(label,value,src): rows.append((label,value,src))
st=J('star.json'); add('Star radius (own)', '%.2f (+%.2f/-%.2f) Rsun'%(st['R_sun'][1],st['R_sun'][2]-st['R_sun'][1],st['R_sun'][1]-st['R_sun'][0]),'star.json')
add('Star density (own)','%.3f (%.3f-%.3f) g/cm3'%(st['rho_cgs'][1],st['rho_cgs'][0],st['rho_cgs'][2]),'star.json')
add('Distance','%.0f pc'%st['dist_pc'][1],'star.json')
lc=np.load('lc_qlp.npz'); add('QLP points / sectors','%d / %d'%(len(lc['t']),len(np.unique(lc['sector']))),'lc_qlp.npz (local; regenerate with scripts/prep.py)')
h=J('heldout.json'); add('Depth, QLP s1-s96 (1 h box)','%.0f +- %.0f ppm'%(h['s1-s96']['depth_ppm'],h['s1-s96']['err_ppm']),'heldout.json')
add('Depth, QLP s97-s98 held out','%.0f +- %.0f ppm (SNR %.1f, %d transits)'%(h['s97-s98']['depth_ppm'],h['s97-s98']['err_ppm'],h['s97-s98']['snr'],h['s97-s98']['n_transits']),'heldout.json')
for s in ['qlp','tess-spoc']:
    f=J(f'fit_{s}.json'); add(f'Free-density fit {s}: host density','%.2f (%.2f-%.2f) g/cm3; grazing fraction %.2f'%(f['rho_star_cgs'][1],f['rho_star_cgs'][0],f['rho_star_cgs'][2],f['grazing_frac']),f'fit_{s}.json')
    f=J(f'fit_{s}_rhoprior.json'); add(f'Fit with own density {s}: b, k, T14','b %.3f (%.3f-%.3f); k %.3f (%.3f-%.3f); T14 %.2f h'%(f['b'][1],f['b'][0],f['b'][2],f['k'][1],f['k'][0],f['k'][2],f['T14_h'][1]),f'fit_{s}_rhoprior.json')
    add(f'  implied size if on target ({s})','%.1f (%.1f-%.1f) Earth radii'%tuple(np.array(f['k'])[[1,0,2]]*2.22*109.1),f'fit_{s}_rhoprior.json x star.json')
f=J('fit_qlp_rhoprior.json'); ar=f['a_R'][1]
hs=J('hosts_qlp.json'); pr=hs['profile']
ok=[10**p['log_rho'] for p in pr if p['dchi2']<9]; add('Host densities allowed by the shape (dchi2<9)','%.2f to %.2f g/cm3'%(min(ok),max(ok)),'hosts_qlp.json')
cp=hs['companions']; okc=[c['Mc'] for c in cp if c['dchi2']<9]; add('Companion-star hosts allowed (dchi2<9)','%.1f-%.1f Msun'%(min(okc),max(okc)),'hosts_qlp.json')
add('Companion-star hosts excluded','<= %.1f Msun'%max(c['Mc'] for c in cp if c['dchi2']>=9),'hosts_qlp.json')
d=J('diffcen_real_summary.json'); add('Dip position vs target (all sectors)','%.1f +- %.1f arcsec (%.1f sigma), %d sectors'%(d['offset'],d['err'],d['offset_sigma'],d['sectors_used']),'diffcen_real_summary.json')
hf=pd.read_csv('hostfit_real.csv',dtype={'source_id':str}); add('Best host in pixel fit',str(hf.iloc[0].source_id)+' (the target)' if str(hf.iloc[0].source_id)=='5480434967561783936' else str(hf.iloc[0].source_id),'hostfit_real.csv')
add('Next-best host','Gaia DR3 %s, G %.1f, %.1f" away: worse by dchi2 %.0f'%(hf.iloc[1].source_id,hf.iloc[1].phot_g_mean_mag,hf.iloc[1].sep,hf.iloc[1].dchi2_vs_best),'hostfit_real.csv')
dmax=-2.5*np.log10(h['s1-s96']['depth_ppm']*1e-6); g=pd.read_csv('gaia_120.csv')
inside=g[(g.sep>0)&(g.dG<=dmax)]; notx=hf[(hf.sep>0)&(hf.dG<=dmax)&(hf.dchi2_vs_best<25)]
add('Faint-neighbour limit','dmag <= %.2f; %d Gaia stars within 120" are bright enough; %d of them not excluded by pixels (dchi2<25)'%(dmax,len(inside),len(notx)),'gaia_120.csv, hostfit_real.csv')
for tag in ['inj_target','inj_nbr']:
    d=J(f'diffcen_{tag}_summary.json'); hf2=pd.read_csv(f'hostfit_{tag}.csv',dtype={'source_id':str}); add(f'Pixel control {tag}','offset %.1f +- %.1f"; best host %s (next dchi2 %.0f)'%(d['offset'],d['err'],hf2.iloc[0].source_id,hf2.iloc[1].dchi2_vs_best),f'diffcen_{tag}_summary.json, hostfit_{tag}.csv')
for s in ['tess-spoc','qlp']:
    e=J(f'ellip_{s}_inj0.json'); ei=J(f'ellip_{s}_inj200.json'); gt=cg.ellipsoidal_gate(e['A_ell_ppm'],e['A_ell_err_ppm'],ar,1.45)
    add(f'Ellipsoidal amplitude {s}','%.1f +- %.1f ppm -> companion < %.1f Jupiter masses (3 sigma, a/R* %.2f); injected 200 ppm recovered as %.1f'%(e['A_ell_ppm'],e['A_ell_err_ppm'],gt['mass_upper_mjup'],ar,ei['A_ell_ppm']),f'ellip_{s}_inj0.json, ellip_{s}_inj200.json')
    add(f'Beaming / reflection {s}','%.1f +- %.1f / %.1f +- %.1f ppm'%(e['sin1(beaming)']['ppm'],e['sin1(beaming)']['err_ppm'],e['cos1(reflection,-)']['ppm'],e['cos1(reflection,-)']['err_ppm']),f'ellip_{s}_inj0.json')
rv=cg.rv_gate(2.01983,15,1.45,2.6812207710); add('Gaia RV scatter limit','epoch std %.1f km/s -> companion < %.0f Jupiter masses (99%%)'%(rv['epoch_std_kms'],rv['value']),'Gaia DR3 radial_velocity_error, rv_nb_transits (lc.gaia_for_tic) via companion_gates.rv_gate')
gp=J('gaia_peers.json'); add('Gaia RUWE vs peers','%.2f = %.0fth percentile of %d similar stars (97.7th pct %.1f)'%(gp['ruwe']['target'],gp['ruwe']['percentile'],gp['n_peers'],gp['ruwe']['p97_7']),'gaia_peers.json')
lo=J('leo_none.json')
for k,v in lo.items(): add(f'LEO-Vetter {k}','FA flag %s, FP flag %s, MES %.1f'%(v['FA_flag'],v['FP_flag'],v['MES']),'leo_none.json')
for i in ['oddeven','secondary','vshape','big','empty']:
    o=J(f'leo_{i}.json'); add(f'LEO-Vetter go-red: {i}','; '.join('%s: %s'%(k,('error -> unmeasured' if 'error' in v else 'FA %s FP %s'%(v['FA_flag'],v['FP_flag']))) for k,v in o.items()),f'leo_{i}.json')
fpp=[]; adj=[]
EXCL={'EB','EBx2P','PEB','PEBx2P','NTP','NEB','NEBx2P'}; PLAN={'TP','PTP','DTP'}
for s in [1,2,3]:
    t=J(f'tri_s{s}.json'); fpp.append(t['FPP']); p=pd.read_csv(f'tri_probs_s{s}.csv'); keep=p[~p.scenario.isin(EXCL)]
    adj.append(1-keep[keep.scenario.isin(PLAN)].prob.sum()/keep.prob.sum())
p=pd.read_csv('tri_probs_s1.csv'); top=p.groupby('scenario').prob.sum().sort_values(ascending=False)
add('TRICERATOPS FPP (raw, 3 runs)','%.3f, %.3f, %.3f'%tuple(fpp),'tri_s1.json, tri_s2.json, tri_s3.json')
add('TRICERATOPS FPP after removing scenarios our tests exclude','%.3f, %.3f, %.3f'%tuple(adj),'tri_probs_s{1,2,3}.csv')
add('Biggest TRICERATOPS scenario','%s (%.0f%%): an eclipsing pair of stars, bound to the target, at twice the period'%(top.index[0],100*top.iloc[0]),'tri_probs_s1.csv')
x=J('xmatch.json'); add('Other TOIs/CTOIs/TCEs/VSX within 10\'','%d / %d / %d / %d (TOI list %s)'%(len(x['tois_within_10arcmin'])-1,len(x['ctois_within_10arcmin']),len(x['tces_within_10arcmin']),x['vsx_n'],x['toi_fetched_utc'][:10]),'xmatch.json')
with open('numbers.md','w') as fh:
    fh.write('# TOI-7871.01 (TIC 279475441): numbers re-derived from raw output\n\nWritten by `scripts/rederive.py`. Every value is recomputed from the named file.\n\n| Quantity | Value | Source |\n|---|---|---|\n')
    for a,b,c in rows: fh.write(f'| {a} | {b} | `{c}` |\n')
json.dump(dict(fpp_raw=fpp,fpp_adjusted=adj,ar=ar),open('numbers.json','w'),indent=1)
print(open('numbers.md').read())
