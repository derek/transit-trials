# LEO-Vetter (Kunimoto et al. 2025) flux-level vetting, FA and FP thresholds, our own stellar parameters.
# usage: leo.py <key> [inject]  inject in {none,empty,oddeven,secondary,vshape,big}; subsets incl. held-out sectors.
import sys,json,os; sys.path.insert(0,'.')
import numpy as np, io, contextlib
from leo_vetter.main import TCELightCurve
from leo_vetter.stellar import quadratic_ldc
from leo_vetter.thresholds import check_thresholds
from cfg import STARS
key=sys.argv[1]; inj=sys.argv[2] if len(sys.argv)>2 else 'none'; S=STARS[key]; P,T0,D=S['P'],S['T0'],S['dur']
st=json.load(open(os.path.expanduser('~/work/out/star.json')))[str(S['tic'])]
Teff=5150. if S['tic']==402710280 else 4010.; R=st['R_sun'][1]; M=st['M_sun'][1]; logg=float(np.log10(27420*M/R**2))
u1,u2=quadratic_ldc(Teff,logg)
star=dict(tic=S['tic'],rad=R,e_rad=(st['R_sun'][2]-st['R_sun'][0])/2,mass=M,e_mass=(st['M_sun'][2]-st['M_sun'][0])/2,Teff=Teff,e_Teff=120.,
          logg=logg,e_logg=0.05,rho=st['rho_sun'][1],e_rho=(st['rho_sun'][2]-st['rho_sun'][0])/2,u1=float(u1),u2=float(u2))
def errs(f,c):
    e=np.empty_like(f)
    for cc in np.unique(c): m=c==cc; e[m]=1.4826*np.median(np.abs(f[m]-np.median(f[m])))
    return e
held={'A':lambda s:s>=100,'B':lambda s:s>=110,'C':lambda s:s>=110}[key]
out={}
for src in (['tc','qlp'] if key=='A' else ['tc','qlp','tess-spoc']):
    z=np.load(os.path.expanduser(f"~/work/data/lc_{S['tic']}_{src}.npz")); t,f,s,c=z['t'],z['f'].copy(),z['sector'],z['cad']; o=np.argsort(t); t,f,s,c=t[o],f[o],s[o],c[o]
    for k2,s2 in STARS.items():
        if k2!=key and s2['tic']==S['tic'] and s2['T0'] is not None and abs(s2['P']-P)>0.01:
            x2=(((t-s2['T0'])/s2['P']+0.5)%1-0.5)*s2['P']; mm=np.abs(x2)>0.6*s2['dur']+0.01; t,f,s,c=t[mm],f[mm],s[mm],c[mm]
    x=(((t-T0)/P+0.5)%1-0.5)*P; n=np.round((t-T0)/P).astype(int)
    if inj=='empty': f[np.abs(x)<1.0*D]=np.nan
    if inj=='oddeven': f[(np.abs(x)<0.5*D)&(n%2==0)]-=S['depth']
    if inj=='secondary': xs=(((t-T0)/P)%1-0.5)*P; f[np.abs(xs)<0.5*D]-=0.5*S['depth']
    if inj=='vshape': xv=(((t-T0)/P+0.25)%1-0.5)*P; f*=1-2*S['depth']*np.clip(1-np.abs(xv)/(0.5*D),0,None)
    if inj=='big': xv=(((t-T0)/P+0.25)%1-0.5)*P; f[np.abs(xv)<0.5*D]*=0.97
    g=np.isfinite(f); t,f,s,c=t[g],f[g],s[g],c[g]; e=errs(f,c)
    T0use=T0-0.25*P if inj in ('vshape','big') else T0
    subsets=[('all',np.ones(len(t),bool))]+([('held-out',held(s))] if inj=='none' and held(s).any() else [])
    for lab,m in subsets:
        kk=f'{src}:{lab}'
        try:
            tl=TCELightCurve(S['tic'],t[m],f[m],f[m],e[m],P,T0use,D); tl.compute_flux_metrics(star,verbose=False)
            b1=io.StringIO()
            with contextlib.redirect_stdout(b1): fa=check_thresholds(tl.metrics,'FA',verbose=True)
            b2=io.StringIO()
            with contextlib.redirect_stdout(b2): fp=check_thresholds(tl.metrics,'FP',verbose=True)
            keys=['MES','N_transit','SHP','DMM','max_SES','CHI','sig_pri','sig_sec','sig_ter','sig_pos','Fred','FA1','FA2','sig_oe','SWEET_Ntran','V_shape','ror','b','rho','Rp','dep','a_Rs','tdur']
            out[kk]={q:(float(tl.metrics[q]) if q in tl.metrics and np.ndim(tl.metrics[q])==0 else None) for q in keys}
            out[kk]['FA_flag']=bool(fa); out[kk]['FP_flag']=bool(fp)
            out[kk]['FA_msgs']=b1.getvalue().strip(); out[kk]['FP_msgs']=b2.getvalue().strip()
        except Exception as ex: out[kk]=dict(error=repr(ex)[:300])
        print(key,inj,kk,{a:(round(b,3) if isinstance(b,float) else b) for a,b in out[kk].items() if b not in (None,'')},flush=True)
json.dump(out,open(os.path.expanduser(f'~/work/out/leo_{key}_{inj}.json'),'w'),indent=1)
