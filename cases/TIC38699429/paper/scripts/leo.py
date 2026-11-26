# LEO-Vetter (Kunimoto et al. 2025) flux-level vetting of TIC 38699429.01
# Input: falsify/data/lc_psf_det.npz (own PSF photometry, detrended with transits masked)
import numpy as np, json, sys
from leo_vetter.main import TCELightCurve
from leo_vetter.stellar import quadratic_ldc
from leo_vetter.thresholds import check_thresholds
z=np.load('../../falsify/data/lc_psf_det.npz'); t,f,e,s=z['t'],z['f'],z['e'],z['s']
o=np.argsort(t); t,f,e,s=t[o],f[o],e[o],s[o]
P,T0,D=11.718181,1329.5262,1.40/24
u1,u2=quadratic_ldc(2914.,5.13)
star=dict(tic=38699429,rad=0.166,e_rad=0.005,mass=0.137,e_mass=0.003,Teff=2914.,e_Teff=157.,
          logg=5.13,e_logg=0.03,rho=42.2/1.408,e_rho=3.8/1.408,u1=float(u1),u2=float(u2))  # rho in solar units
out={}
for lab,m in [('all',np.ones(len(t),bool)),('S1-S69 (search data)',s<=69),('S87-S98 (held out)',s>=87)]:
    tl=TCELightCurve(38699429,t[m],f[m],f[m],e[m],P,T0,D)
    tl.compute_flux_metrics(star,verbose=False)
    print('==',lab); fa=check_thresholds(tl.metrics,'FA',verbose=True); fp=check_thresholds(tl.metrics,'FP',verbose=True)
    keys=['MES','N_transit','new_MES','new_N_transit','SHP','DMM','max_SES','CHI','sig_pri','sig_sec','sig_ter','sig_pos','Fred','FA1','FA2','sig_oe','SWEET_Ntran','V_shape','ror','b','rho','Rp','dep','a_Rs','tdur']
    out[lab]={k:(float(tl.metrics[k]) if k in tl.metrics and np.ndim(tl.metrics[k])==0 else None) for k in keys}
    out[lab]['FA_flag']=bool(fa); out[lab]['FP_flag']=bool(fp)
    print({k:v for k,v in out[lab].items() if v is not None})
json.dump(out,open('../data/leo_vetter.json','w'),indent=1)
