# Transit fit of the single event + period estimate. Star density from our own Gaia-based radius.
import numpy as np, batman, emcee, json
z=np.load('lc/193980106.npz'); TC=3575.8388
g=(z['q']==0)&np.isfinite(z['f']); t_all=z['t'][g]
m=g&(np.abs(z['t']-TC)<1.0); t=z['t'][m]; f=z['f'][m].astype(float)
# --- own stellar parameters (Gaia DR3 G, parallax, A_G; Andrae+2018 BC_G; Teff combined TIC/GSP-Phot) ---
G,plx,AG=10.628263,7.104641,0.118; rng=np.random.default_rng(0); N=20000
Teff=rng.normal(5670,100,N); dT=Teff-5772
BC=6.0e-02+6.731e-05*dT-6.647e-08*dT**2+2.859e-11*dT**3-7.197e-15*dT**4
Mg=G-5*np.log10(1000/rng.normal(plx,0.0103,N)/10)-rng.normal(AG,0.03,N)
L=10**(-0.4*(Mg+BC-4.74)); R=np.sqrt(L)/(Teff/5772)**2
M=rng.normal(1.0,0.06,N)   # main-sequence G dwarf, [M/H]~+0.2 (Gaia GSP-Phot); 6% scatter
rho=M/R**3
star=dict(L=[float(np.median(L)),float(L.std())],R=[float(np.median(R)),float(R.std())],M=[1.0,0.06],rho_sun=[float(np.median(rho)),float(rho.std())])
print(star)
rmu,rsd=star['rho_sun']
# coverage: periods for which another transit would land in TESS data we have (SPOC FFI; QLP covers the same sectors)
tt=np.sort(t_all)
def covered(P):
    n=np.arange(-int(2000/P)-1,int(2000/P)+2); n=n[n!=0]; tc=TC+n*P
    i=np.searchsorted(tt,tc); i=np.clip(i,1,len(tt)-1)
    d=np.minimum(abs(tt[i]-tc),abs(tt[i-1]-tc)); return np.any(d<0.08)
u=[0.38,0.22]   # quadratic LD, TESS band, Teff 5700 logg 4.5 (Claret 2017, approx)
def model(th,t):
    t0,lnP,k,b,c0,c1=th[:6]; P=np.exp(lnP)
    rh=np.exp(th[6]) if len(th)>6 else rmu
    a=(6.674e-8*rh*1.41*(P*86400)**2/(3*np.pi))**(1/3)
    if b>=a: return None
    p=batman.TransitParams(); p.t0=t0;p.per=P;p.rp=k;p.a=a;p.inc=np.degrees(np.arccos(b/a));p.ecc=0;p.w=90;p.u=u;p.limb_dark='quadratic'
    return batman.TransitModel(p,t,supersample_factor=3,exp_time=200/86400).light_curve(p)*(c0+c1*(t-TC))
sig=np.std(np.diff(f))/np.sqrt(2)
def lnp(th):
    t0,lnP,k,b,c0,c1,lr=th
    if not(0<k<0.3 and 0<=b<1+k and 1<np.exp(lnP)<5000 and abs(t0-TC)<0.1): return -np.inf
    if covered(np.exp(lnP)): return -np.inf
    mo=model(th,t)
    if mo is None: return -np.inf
    return -0.5*np.sum((f-mo)**2)/sig**2-0.5*((np.exp(lr)-rmu)/rsd)**2
nw=40; p0=np.array([TC,np.log(150),0.08,0.3,1,0,np.log(rmu)])
P0=p0+np.c_[[1e-3]*nw,rng.normal(0,0.5,nw),rng.normal(0,0.005,nw),rng.uniform(-0.2,0.4,nw),[1e-5]*nw,[1e-6]*nw,[0.01]*nw].T.T if False else None
P0=np.array([p0+np.array([rng.normal(0,1e-3),rng.normal(0,0.5),rng.normal(0,0.005),rng.uniform(-0.25,0.4),rng.normal(0,1e-5),rng.normal(0,1e-6),rng.normal(0,0.01)]) for _ in range(nw)])
P0[:,3]=np.abs(P0[:,3])
S=emcee.EnsembleSampler(nw,7,lnp); S.run_mcmc(P0,6000,progress=False)
ch=S.get_chain(discard=2000,thin=10,flat=True)
P=np.exp(ch[:,1]); k=ch[:,2]; b=ch[:,3]
q=lambda x:[float(np.percentile(x,16)),float(np.median(x)),float(np.percentile(x,84))]
Rp=k*np.exp(ch[:,6]*0)*star['R'][0]*109.1
out=dict(star=star,sig_ppm=float(sig*1e6),P_days=q(P),P_5_95=[float(np.percentile(P,5)),float(np.percentile(P,95))],k=q(k),b=q(b),Rp_earth=q(Rp),Rp_jup=q(Rp/11.2),
  depth_ppm=float((1-model(np.median(ch,0),np.array([np.median(ch[:,0])]))[0]/np.median(ch[:,4]))*1e6),t0_btjd=q(ch[:,0]),
  T14_h=None,acc=float(np.mean(S.acceptance_fraction)))
# allowed-period windows from coverage alone
grid=np.exp(np.linspace(np.log(1),np.log(3000),20000)); al=np.array([not covered(p) for p in grid])
edges=np.flatnonzero(np.diff(al.astype(int)))
out['shortest_allowed_P']=float(grid[al][0]); out['allowed_fraction_1_to_3000d']=float(al.mean())
out['allowed_windows_below_200d']=[[float(grid[i+1]),float(grid[j])] for i,j in zip(edges[::2],edges[1::2]) if grid[i+1]<200][:20]
# mean stellar density -> circular period with b=0 (from duration only), for reference
json.dump(out,open('c1/fit.json','w'),indent=1); print(json.dumps(out,indent=1))
np.save('c1/chain.npy',ch)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(13,4))
best=ch[np.argmax([lnp(x) for x in ch[::50]])*50]
tm=np.linspace(t.min(),t.max(),3000)
ax[0].plot((t-TC)*24,f,'.',ms=2,color='.6'); ax[0].plot((tm-TC)*24,model(best,tm),'r'); ax[0].set_xlabel('hours from mid-transit'); ax[0].set_title('TIC 193980106 single transit, sector 83 (TESS-SPOC 200 s)')
ax[1].hist(np.log10(P),80,color='C0'); ax[1].set_xlabel('log10 period (days)'); ax[1].set_title('period estimate (circular orbit, own stellar density, coverage gaps)')
plt.tight_layout(); plt.savefig('c1/fit.png',dpi=80)
