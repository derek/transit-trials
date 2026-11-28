import json, numpy as np, pandas as pd, glob, sys
sys.path.insert(0,'/mnt/project-files/shared-data'); import lccache as lc
from ltte import *
D,T,y,e=data(); J=json.load(open('ltte_fit.json')); xb=np.array(J['best'])
inj=sum([json.load(open(f)) for f in glob.glob('inj_*.json')],[]); jk=json.load(open('jack.json'))
P2s=np.array([r['P2_yr'] for r in inj]); As=np.array([r['A'] for r in inj]); es=np.array([r['e'] for r in inj])
out=dict(best=dict(P2_yr=xb[0]/365.25,A_min=xb[2],e=xb[3],omega_rad=xb[4],Tperi_btjd=xb[1],chi2=J['chi2'],n=J['n'],dof=J['n']-7),
         inj=dict(n=len(inj),P2_yr_sd=float(P2s.std()),A_sd=float(As.std()),e_sd=float(es.std()),P2_range=[float(P2s.min()),float(P2s.max())]),
         jack=dict(P2_range=[min(r['P2_yr'] for r in jk[1:]),max(r['P2_yr'] for r in jk[1:])],tess_only_P2=jk[0]['P2_yr'],tess_only_grid=jk[0]['grid']))
# polynomial alternatives
X3=np.vstack([(T-T0)**k for k in range(4)]).T; c,*_=np.linalg.lstsq(X3/e[:,None],y/e,rcond=None); out['cubic_chi2']=float(np.sum(((y-X3@c)/e)**2))
X2=X3[:,:3]; c,*_=np.linalg.lstsq(X2/e[:,None],y/e,rcond=None); out['quadratic_chi2']=float(np.sum(((y-X2@c)/e)**2))
# ASAS predicted from TESS-only family: for each TESS-only grid fit, chi2 of ASAS points (no refit)
isA=(D.src=='asas3').values
_,_,o=fitbest(T[~isA],y[~isA],e[~isA])
pred=[]
for P2,c2,x in o:
    pred.append(dict(P2_yr=P2/365.25,tess_chi2=c2,asas_chi2_no_refit=float(np.sum(((y[isA]-model(x,T[isA]))/e[isA])**2))))
out['asas_hindcast']=pred
# mass function
A=xb[2]*60; asini=A*299792.458/1.495978707e8   # AU
f=asini**3/(xb[0]/365.25)**2; out['asini_AU']=asini; out['f_m_Msun']=f
for M12 in (2.4,2.6,2.8):
    m=np.linspace(0.05,5,50000); g=m**3/(M12+m)**2; out[f'm3_min_Msun_if_M12_{M12}']=float(m[np.argmin(np.abs(g-f))])
g=lc.gaia_for_tic(167304040); out['gaia']={k:(float(g[k]) if g.get(k) is not None else None) for k in ['parallax','parallax_error','phot_g_mean_mag','bp_rp','ruwe','teff_gspphot','astrometric_excess_noise_sig']}
plx=g['parallax']; out['M_G_no_extinction']=float(g['phot_g_mean_mag']+5*np.log10(plx/100.))
json.dump(out,open('summary.json','w'),indent=1,default=float)
print(json.dumps({k:v for k,v in out.items() if k not in ('asas_hindcast','jack')},indent=1,default=float)); print(out['jack']['P2_range'])
for r in pred: print('%5.1f yr tess %.1f asas %.1f'%(r['P2_yr'],r['tess_chi2'],r['asas_chi2_no_refit']))
# figure
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,1,figsize=(9,6),sharex=True,gridspec_kw=dict(height_ratios=[3,1]))
yr=lambda t: 2000+(t+2457000-2451544.5)/365.25
lin=xb[5]+xb[6]*(T-T0); tt=np.linspace(T.min()-300,T.max()+2500,2000)
for s,c,lab in [('asas3','C0','ASAS (2000-2009), season bins'),('tess','C3','TESS (2018-2026), per sector')]:
    k=D.src.str.startswith(s).values
    ax[0].errorbar(yr(T[k]),y[k]-lin[k],e[k],fmt='o',ms=3,color=c,label=lab)
    ax[1].errorbar(yr(T[k]),y[k]-model(xb,T[k]),e[k],fmt='o',ms=3,color=c)
ax[0].plot(yr(tt),model(xb,tt)-(xb[5]+xb[6]*(tt-T0)),'k-',lw=1,label='third star, 16-year orbit (best fit)')
ax[0].axvspan(yr(T.max()),yr(tt.max()),color='0.92'); ax[0].text(yr(T.max())+0.3,ax[0].get_ylim()[0]*0.85 if True else 0,'forecast',fontsize=8,color='0.4')
ax[0].set_ylabel('eclipses early (-) / late (+), minutes'); ax[0].legend(fontsize=8,loc='upper right')
ax[1].axhline(0,color='k',lw=0.5); ax[1].set_ylabel('left over, min'); ax[1].set_xlabel('year')
fig.suptitle('TIC 167304040: eclipse timing over 26 years'); fig.tight_layout(); fig.savefig('TIC167304040_oc_26yr.png',dpi=120)
