# Companion-host test: could the transit be a planet orbiting an unresolved, fainter bound companion?
# For each companion mass Mc, the companion's radius, density and RP-band (~TESS) flux ratio come from the
# Pecaut & Mamajek dwarf table. The light curve is refit with stellar density fixed to the companion's and
# the depth diluted by the primary's light; only k and b are free. Delta-chi2 vs the target-host fit.
import numpy as np, json
from scipy.optimize import minimize
import tfit
tab=[l.split() for l in open('../data/eem.txt') if l[:1]=='M' and len(l.split())>30 and l.split()[1].isdigit()][:21]
tab+= [l.split() for l in open('../data/eem.txt') if l[:2]=='L0' and len(l.split())>30][:1]
R=np.array([float(r[6]) for r in tab]); M=np.array([float(r[30]) for r in tab])
MG=np.array([float(r[13]) for r in tab]); GRP=np.array([float(r[12]) for r in tab]); MRP=MG-GRP
o=np.argsort(M); R,M,MRP=R[o],M[o],MRP[o]
Mp,Rp=0.1366,0.1658; MRPp=float(np.interp(Mp,M,MRP))
ML=np.array([1329.52784,11.7181617,0.1698,0.0,1.700,0.218,0.280,0.00652,0.00764,0.01520])  # MCMC medians (tfit.json)
def best(lrho,dil):
    # dil = fraction of total light from the host (1 = no dilution)
    def nl(x):
        k,b=x; p=ML.copy(); p[2]=k; p[3]=abs(b); p[4]=lrho
        if not(0<k<0.9 and abs(b)<1+k): return 1e30
        m=tfit.model(p); m=1-(1-m)*dil
        sig2=tfit.e**2+p[7:][tfit.grp]**2; r=tfit.f-m; return 0.5*np.sum(r*r/sig2+np.log(sig2))
    rs=[minimize(nl,[k0,b0],method='Nelder-Mead',options=dict(xatol=1e-5,fatol=1e-3)) for k0 in (0.17/np.sqrt(dil),0.3/np.sqrt(dil)) for b0 in (0.1,0.6,0.9)]
    r=min(rs,key=lambda r:r.fun); return r.fun,r.x
rho_p=Mp*1.989e33/(4/3*np.pi*(Rp*6.957e10)**3)
ref,xr=best(np.log10(rho_p),1.0); print('target host: rho %.1f k %.3f b %.2f'%(rho_p,*np.abs(xr)))
out=[dict(Mc=Mp,role='target',rho=rho_p,dil=1,k=float(abs(xr[0])),b=float(abs(xr[1])),dchi2=0.0)]
for Mc in [0.13,0.12,0.11,0.10,0.095,0.09,0.085,0.08,0.075]:
    Rc=float(np.interp(Mc,M,R)); fr=10**(-0.4*(float(np.interp(Mc,M,MRP))-MRPp)); dil=fr/(1+fr)
    rho=Mc*1.989e33/(4/3*np.pi*(Rc*6.957e10)**3)
    v,x=best(np.log10(rho),dil); k=abs(x[0])
    out.append(dict(Mc=Mc,role='companion',Rc=Rc,rho=rho,flux_ratio=fr,dil=dil,k=float(k),b=float(abs(x[1])),Rp_Rearth=float(k*Rc*109.1),dchi2=float(2*(v-ref))))
    print('Mc %.3f Rc %.3f rho %.0f F_c/F_p %.3f k %.3f b %.2f Rp %.1f Re dchi2 %+.1f'%(Mc,Rc,rho,fr,k,abs(x[1]),k*Rc*109.1,2*(v-ref)))
json.dump(out,open('../data/comphost.json','w'),indent=1)
