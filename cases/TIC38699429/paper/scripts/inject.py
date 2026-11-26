# "Make every check go red once": inject false-positive signals into the real light curve with the
# candidate divided out, and confirm LEO-Vetter (and our odd/even measurement) flag them.
import numpy as np, json, batman, warnings; warnings.filterwarnings('ignore')
from leo_vetter.main import TCELightCurve
from leo_vetter.stellar import quadratic_ldc
from leo_vetter.thresholds import check_thresholds
import io, contextlib
z=np.load('../../falsify/data/lc_psf_det.npz'); t,f,e,s=z['t'],z['f'],z['e'],z['s']; o=np.argsort(t); t,f,e,s=t[o],f[o],e[o],s[o]
F=json.load(open('../data/tfit_6000.json')); P=F['P'][0]; T0=F['t0'][0]; D=F['T14_h'][0]/24
def tmodel(k,b,t0=T0,per=P,rho=50.):
    pm=batman.TransitParams(); ar=(rho*6.674e-8*(per*86400)**2/(3*np.pi))**(1/3)
    pm.per=per;pm.t0=t0;pm.rp=k;pm.a=ar;pm.inc=np.degrees(np.arccos(b/ar));pm.ecc=0;pm.w=90;pm.u=[0.25,0.3];pm.limb_dark='quadratic'
    return batman.TransitModel(pm,t,supersample_factor=7,exp_time=0.0208).light_curve(pm)
best=tmodel(F['k'][0],F['b'][0]); resid=f/best
star=dict(tic=1,rad=0.166,e_rad=0.005,mass=0.137,e_mass=0.003,Teff=2965.,e_Teff=100.,logg=5.13,e_logg=0.03,rho=42.3/1.408,e_rho=4/1.408)
u1,u2=quadratic_ldc(2965.,5.13); star['u1'],star['u2']=float(u1),float(u2)
ep=np.round((t-T0)/P).astype(int); odd=ep%2==1
ph=(((t-T0)/P+0.5)%1-0.5)*P
def vshape(depth):  # triangular eclipse, same total duration
    return 1-depth*np.clip(1-np.abs(ph)/(D/2),0,None)
def secondary(depth):
    ph2=(((t-T0-P/2)/P+0.5)%1-0.5)*P; return 1-depth*(np.abs(ph2)<D/2)
def oddeven_sigma(ff,m):
    ine=np.abs(ph)<0.3*D; oot=(np.abs(ph)>D)&(np.abs(ph)<4*D)
    r=[]
    for sel in (odd,~odd):
        a=ine&sel&m; b=oot&sel&m; w=1/np.where(s<=13,0.0117,np.where(s<=55,0.0192,0.0336))**2
        dd=np.average(ff[b],weights=w[b])-np.average(ff[a],weights=w[a]); r.append((dd,1/np.sqrt(w[a].sum())))
    return r[0][0],r[1][0],(r[0][0]-r[1][0])/np.hypot(r[0][1],r[1][1])
cases={'control: real data':f,
 'empty: candidate removed':resid,
 'EB at 2P: odd 2.9%, even 2.0%':resid*np.where(odd,tmodel(0.170,0.2),tmodel(0.141,0.2)),
 'EB at 2P: odd 2.9%, even 2.4%':resid*np.where(odd,tmodel(0.170,0.2),tmodel(0.155,0.2)),
 'secondary eclipse 0.8% at phase 0.5':f*secondary(0.008),
 'V-shaped (grazing EB) 2.9%':resid*vshape(0.040),
 'too large: 30% eclipse':resid*tmodel(0.55,0.2),
}
out={}
for name,ff in cases.items():
    for lab,m in [('all',np.ones(len(t),bool)),('30-min only (S1-S13)',s<=13)]:
        if lab!='all' and 'odd' not in name and 'control' not in name: continue
        tl=TCELightCurve(1,t[m],ff[m],ff[m],e[m],P,T0,D)
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            try: tl.compute_flux_metrics(star,verbose=False); fa=check_thresholds(tl.metrics,'FA',verbose=True); fp=check_thresholds(tl.metrics,'FP',verbose=True)
            except Exception as ex: fa=fp=None; print('ERROR',ex)
        msgs=[x for x in buf.getvalue().splitlines() if x.strip()]
        do,de,sg=oddeven_sigma(ff,m)
        key=f'{name} [{lab}]'; out[key]=dict(FA_flag=None if fa is None else bool(fa),FP_flag=None if fp is None else bool(fp),messages=msgs,
            our_odd=do,our_even=de,our_oddeven_sigma=sg)
        print(key,'| FA',fa,'FP',fp,'|',msgs,'| odd/even %.4f %.4f %.1f sigma'%(do,de,sg),flush=True)
json.dump(out,open('../data/inject_fail.json','w'),indent=1,default=str)
