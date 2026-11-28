# TRICERATOPS false-positive probability for TOI-7871.01 (patched 1.1.0; run patch_triceratops.py first).
# Apertures: pixels within 1.5 px of the target in sectors 13, 37 and 90 (TRICERATOPS's own pixel frame).
# Light curve: QLP, detrended, folded, binned 10 min in phase, +-0.25 d.  usage: tri.py [seed]
import numpy as np, warnings, json, sys; warnings.filterwarnings('ignore')
import triceratops.triceratops as tr
P,T0=2.6812207710,2460931.895775-2457000
seed=int(sys.argv[1]) if len(sys.argv)>1 else 1; np.random.seed(seed)
secs=[13,37,90]
T=tr.target(ID=279475441,sectors=np.array(secs),search_radius=10)
print(T.stars[['ID','Tmag','Teff','rad','mass','plx','sep (arcsec)']].head(10).to_string())
aps=[]
print('TESScut sectors obtained:',len(T.pix_coords),'of',len(secs))
if len(T.pix_coords)==0: raise SystemExit('UNMEASURED: no TESScut for TRICERATOPS')
for i in range(len(T.pix_coords)):
    tx,ty=T.pix_coords[i][0]
    aps.append(np.array([[int(np.floor(tx+0.5))+dx,int(np.floor(ty+0.5))+dy] for dx in range(-2,3) for dy in range(-2,3) if np.hypot(int(np.floor(tx+0.5))+dx-tx,int(np.floor(ty+0.5))+dy-ty)<1.5]))
T.calc_depths(tdepth=600e-6,all_ap_pixels=aps)
print(T.stars[['ID','sep (arcsec)','tdepth']].head(10).to_string())
z=np.load('lc_qlp.npz'); t,f=z['t'],z['f']
x=(((t-T0)/P+0.5)%1-0.5)*P; m=np.abs(x)<0.25; xx=x[m]; ff=f[m]
sd=np.std(ff[np.abs(xx)>0.1])
bb=np.round(xx/0.007); uu,iv=np.unique(bb,return_inverse=True); cc=np.bincount(iv)
xb=np.bincount(iv,xx)/cc; fb=np.bincount(iv,ff)/cc; eb=sd/np.sqrt(cc)
T.calc_probs(time=xb,flux_0=fb,flux_err_0=float(np.median(eb)),P_orb=P,parallel=True)
print('FPP',T.FPP,'NFPP',T.NFPP,flush=True)
pr=T.probs.sort_values('prob',ascending=False)
print(pr.head(12)[['ID','scenario','prob','R_p' if 'R_p' in pr else 'prob']].to_string())
pr.to_csv(f'tri_probs_s{seed}.csv',index=False)
json.dump(dict(FPP=float(T.FPP),NFPP=float(T.NFPP),seed=seed,sectors_requested=secs,n_sectors_obtained=len(T.pix_coords)),open(f'tri_s{seed}.json','w'))
