# One-page summary figure for TOI-7871.01: folded dip, where the dip comes from, which host densities
# fit, and the (absent) egg-shape wiggle.
import numpy as np, json, pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P,T0=2.6812207710,2460931.895775-2457000
fig,ax=plt.subplots(2,2,figsize=(11,8.5))
# (a) fold
z=np.load('lc_qlp.npz'); t,f=z['t'],z['f']; x=(((t-T0)/P+0.5)%1-0.5)*P*24
for lab,zz,c in [('QLP',z,'k')]:
    b=np.round(x/0.25); m=np.abs(x)<6
    u,iv=np.unique(b[m],return_inverse=True); n=np.bincount(iv); xb=np.bincount(iv,x[m])/n; fb=np.bincount(iv,f[m])/n
    eb=np.std(f[m][np.abs(x[m])>3])/np.sqrt(n)
    ax[0,0].errorbar(xb,(fb-1)*1e6,eb*1e6,fmt='o',ms=3,color=c,label='QLP, 41 sectors, 15-min bins')
z2=np.load('lc_tess-spoc.npz'); x2=(((z2['t']-T0)/P+0.5)%1-0.5)*P*24; m=np.abs(x2)<6; b=np.round(x2[m]/0.25)
u,iv=np.unique(b,return_inverse=True); n=np.bincount(iv); ax[0,0].plot(np.bincount(iv,x2[m])/n,(np.bincount(iv,z2['f'][m])/n-1)*1e6,'s',ms=3,color='tab:orange',alpha=0.7,label='TESS-SPOC, 25 sectors')
ax[0,0].axvspan(-2.6,2.6,color='tab:blue',alpha=0.08,label='duration if it crossed the star centrally (5.2 h)')
ax[0,0].set(xlabel='hours from mid-dip',ylabel='brightness change (ppm)',title='(a) The dip: real, but only ~1.8 h long'); ax[0,0].legend(fontsize=7)
# (b) pixels
g=pd.read_csv('gaia_120.csv'); dc=json.load(open('diffcen_real.json')); sm=json.load(open('diffcen_real_summary.json'))
dE=g.sep*np.sin(np.radians(g.pa)); dN=g.sep*np.cos(np.radians(g.pa)); mm=g.sep<60
ax[0,1].scatter(dE[mm],dN[mm],s=np.clip(200*10**(-0.25*g.dG[mm]),4,200),c='gray',label='Gaia stars (size = brightness)')
for i,r in g[mm&(g.sep>0)&(g.dG<7)].iterrows(): ax[0,1].annotate('G %.1f'%r.phot_g_mean_mag,(dE[i],dN[i]),fontsize=7,xytext=(3,3),textcoords='offset points')
r=[d for d in dc if d['err']<25 and d['oot_offset_from_gaia']<10]
ax[0,1].errorbar([d['dE'] for d in r],[d['dN'] for d in r],xerr=[d['err'] for d in r],yerr=[d['err'] for d in r],fmt='.',color='tab:blue',alpha=0.25,label='dip position, single sectors')
ax[0,1].errorbar(sm['mean_dE'],sm['mean_dN'],xerr=sm['err'],yerr=sm['err'],fmt='*',ms=14,color='red',label='dip position, all sectors (%.1f" ± %.1f")'%(sm['offset'],sm['err']))
ax[0,1].set(xlim=(40,-40),ylim=(-40,40),xlabel='arcsec east',ylabel='arcsec north',title='(b) Which star dims? The target (1 TESS pixel = 21")'); ax[0,1].legend(fontsize=7,loc='lower left'); ax[0,1].set_aspect('equal')
# (c) host density
h=json.load(open('hosts_qlp.json')); pr=h['profile']
ax[1,0].plot([10**p['log_rho'] for p in pr],[p['dchi2'] for p in pr],'k-o',ms=3,label='fit with host density fixed')
ax[1,0].axvspan(0.15,0.23,color='tab:green',alpha=0.3,label='the target star (measured)')
cps=h['companions']; mn=min(p['nll'] for p in pr)
ax[1,0].plot([c['rho'] for c in cps],[c['dchi2']+h['target']['dchi2_vs_profile_min'] for c in cps],'r^',label='hidden companion star hosts (0.1-1.2 Msun)')
ax[1,0].axhline(9,ls=':',color='gray'); ax[1,0].set(xscale='log',ylim=(-1,30),xlabel='host star density (g/cm³)',ylabel='Δχ² (higher = worse fit)',title='(c) The shape fits the target only if grazing,\nbut fits a fainter companion star just as well'); ax[1,0].legend(fontsize=7)
# (d) ellipsoidal
e=json.load(open('ellip_tess-spoc_inj0.json'))
ph=np.linspace(0,1,200)
ax[1,1].plot(ph,-e['A_ell_ppm']*np.cos(4*np.pi*ph),'k',label='measured: %.0f ± %.0f ppm'%(e['A_ell_ppm'],e['A_ell_err_ppm']))
ax[1,1].fill_between(ph,-3*e['A_ell_err_ppm']*np.ones_like(ph),3*e['A_ell_err_ppm'],color='k',alpha=0.1,label='3σ allowed band')
for Mc,ls in [(0.08,'--'),(0.013,':')]:
    A=1.21*(Mc/1.45)*(1/4.06)**3*1e6; ax[1,1].plot(ph,-A*np.cos(4*np.pi*ph),ls,label='expected if %s (%.0f ppm)'%('a 0.08 Msun star' if Mc>0.05 else 'a 13 Jupiter-mass brown dwarf',A))
ax[1,1].set(ylim=(-150,150),xlabel='orbital phase',ylabel='ppm',title='(d) No egg-shape wiggle: nothing heavy orbits the target'); ax[1,1].legend(fontsize=7)
fig.suptitle('TOI-7871.01 (TIC 279475441): desk re-vet',fontsize=13); fig.tight_layout()
fig.savefig('figures/TIC279475441_summary.png',dpi=110)
