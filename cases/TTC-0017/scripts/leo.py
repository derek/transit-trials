# LEO-Vetter (Kunimoto et al. 2025) flux-level vetting of TOI-7871.01, on QLP and TESS-SPOC light curves.
# Data subsets: all; QLP sectors 97-98 alone (newer than the s1-s96 search that produced the TOI = held out).
# Stellar parameters: our own (star.json). usage: leo.py [inject]  inject in {none,empty,oddeven,secondary,vshape,big}
import numpy as np, json, sys
from leo_vetter.main import TCELightCurve
from leo_vetter.stellar import quadratic_ldc
from leo_vetter.thresholds import check_thresholds
inj=sys.argv[1] if len(sys.argv)>1 else 'none'
P,T0,D=2.6812207710,2460931.895775-2457000,1.7/24
st=json.load(open('star.json'))
u1,u2=quadratic_ldc(6650.,3.91)
star=dict(tic=279475441,rad=2.22,e_rad=0.11,mass=1.45,e_mass=0.20,Teff=6650.,e_Teff=150.,logg=3.91,e_logg=0.07,
          rho=0.186/1.408,e_rho=0.039/1.408,u1=float(u1),u2=float(u2))
def errs(f,c):
    e=np.empty_like(f)
    for cc in np.unique(c):
        m=c==cc; e[m]=1.4826*np.median(np.abs(f[m]-np.median(f[m])))
    return e
out={}
for src in ['qlp','tess-spoc']:
    z=np.load(f'lc_{src}.npz'); t,f,s,c=z['t'],z['f'].copy(),z['sector'],z['cad']; o=np.argsort(t); t,f,s,c=t[o],f[o],s[o],c[o]
    x=(((t-T0)/P+0.5)%1-0.5)*P; n=np.round((t-T0)/P).astype(int)
    if inj=='empty': f[np.abs(x)<1.0*D]=np.nan
    if inj=='oddeven': f[(np.abs(x)<0.5*D)&(n%2==0)]-=1500e-6
    if inj=='secondary': xs=(((t-T0)/P)%1-0.5)*P; f[np.abs(xs)<0.5*D]-=500e-6
    if inj=='vshape':   # replace the dip with a deep V (diluted grazing EB-like), outside the real dip phase
        xv=(((t-T0)/P+0.25)%1-0.5)*P; f*=1-0.004*np.clip(1-np.abs(xv)/(0.5*D),0,None)
    if inj=='big':      # a 3% flat-bottomed eclipse at phase 0.25 (too big for a planet)
        xv=(((t-T0)/P+0.25)%1-0.5)*P; f[np.abs(xv)<0.5*D]*=0.97
    g=np.isfinite(f); t,f,s,c=t[g],f[g],s[g],c[g]
    e=errs(f,c)
    Puse,T0use=(P,T0-0.25*P) if inj in ('vshape','big') else (P,T0)
    subsets=[('all',np.ones(len(t),bool))]+([('s97-s98 held out',s>=97)] if src=='qlp' and inj=='none' else [])
    for lab,m in subsets:
        key=f'{src}:{lab}'
        try:
            tl=TCELightCurve(279475441,t[m],f[m],f[m],e[m],Puse,T0use,D)
            tl.compute_flux_metrics(star,verbose=False)
            print('==',key); fa=check_thresholds(tl.metrics,'FA',verbose=True); fp=check_thresholds(tl.metrics,'FP',verbose=True)
            keys=['MES','N_transit','SHP','DMM','max_SES','CHI','sig_pri','sig_sec','sig_ter','sig_pos','Fred','FA1','FA2','sig_oe','SWEET_Ntran','V_shape','ror','b','rho','Rp','dep','a_Rs','tdur','Fpri','Fsec']
            out[key]={k:(float(tl.metrics[k]) if k in tl.metrics and np.ndim(tl.metrics[k])==0 else None) for k in keys}
            out[key]['FA_flag']=bool(fa); out[key]['FP_flag']=bool(fp)
        except Exception as ex:
            out[key]=dict(error=repr(ex)[:300]); print(key,'ERROR',ex)
json.dump(out,open(f'leo_{inj}.json','w'),indent=1)
for k,v in out.items(): print(k,{a:(round(b,3) if isinstance(b,float) else b) for a,b in v.items() if b is not None})
