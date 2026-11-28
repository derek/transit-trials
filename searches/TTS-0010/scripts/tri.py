# TRICERATOPS false-positive probability (patched 1.1.0: run toi-revet/.../patch_triceratops.py first).
# Apertures: pixels within 1.5 px of the target in TRICERATOPS's own pixel frame. Light curve: our TESScut
# photometry, folded (A: on each event's measured mid-time), binned 10 min, +-3 durations.
# usage: tri.py <key> <seed>
import sys,os,json,warnings,io,contextlib; warnings.filterwarnings('ignore'); sys.path.insert(0,'.')
import numpy as np
import triceratops.triceratops as tr
from cfg import STARS
key=sys.argv[1]; seed=int(sys.argv[2]); np.random.seed(seed); S=STARS[key]; P,T0,D=S['P'],S['T0'],S['dur']
secs={'A':[39,93,100,102],'B':[6,32,98],'C':[6,32,98]}[key]
log=io.StringIO()
with contextlib.redirect_stdout(log):
    T=tr.target(ID=S['tic'],sectors=np.array(secs),search_radius=10)
print(log.getvalue()[-500:])
if len(T.pix_coords)==0: raise SystemExit('UNMEASURED: no TESScut for TRICERATOPS')
aps=[]
for i in range(len(T.pix_coords)):
    tx,ty=T.pix_coords[i][0]
    aps.append(np.array([[int(np.floor(tx+0.5))+dx,int(np.floor(ty+0.5))+dy] for dx in range(-2,3) for dy in range(-2,3) if np.hypot(int(np.floor(tx+0.5))+dx-tx,int(np.floor(ty+0.5))+dy-ty)<1.5]))
dep={'A':2050e-6,'B':470e-6,'C':1000e-6}[key]
T.calc_depths(tdepth=dep,all_ap_pixels=aps)
print(T.stars[['ID','Tmag','sep (arcsec)','tdepth']].head(8).to_string())
z=np.load(os.path.expanduser(f"~/work/data/lc_{S['tic']}_tc.npz")); t,f=z['t'],z['f']
for k2,s2 in STARS.items():
    if k2!=key and s2['tic']==S['tic'] and s2['T0'] is not None and abs(s2['P']-P)>0.01:
        x2=(((t-s2['T0'])/s2['P']+0.5)%1-0.5)*s2['P']; mm=np.abs(x2)>0.6*s2['dur']+0.01; t,f=t[mm],f[mm]
if key=='A':
    x=np.full(len(t),9.0)
    for e in json.load(open(os.path.expanduser('~/work/out/evfit_A_tc_no66.json'))):
        w=np.abs(t-e['tc_btjd'])<0.8; x[w]=t[w]-e['tc_btjd']
else: x=(((t-T0)/P+0.5)%1-0.5)*P
m=np.abs(x)<3*D; xx=x[m]; ff=f[m]; sd=np.std(ff[np.abs(xx)>0.8*D])
bb=np.round(xx/(10/1440)); uu,iv=np.unique(bb,return_inverse=True); cc=np.bincount(iv)
xb=np.bincount(iv,xx)/cc; fb=np.bincount(iv,ff)/cc; eb=sd/np.sqrt(cc)
log2=io.StringIO()
with contextlib.redirect_stdout(log2):
    T.calc_probs(time=xb,flux_0=fb,flux_err_0=float(np.median(eb)),P_orb=P,parallel=True)
L=log2.getvalue(); skipped='No field-star population available' in L
pr=T.probs.sort_values('prob',ascending=False)
print('FPP',T.FPP,'NFPP',T.NFPP,'background skipped:',skipped); print(pr.head(8)[['ID','scenario','prob']].to_string())
os.makedirs(os.path.expanduser('~/work/out/tri'),exist_ok=True)
pr.to_csv(os.path.expanduser(f'~/work/out/tri/probs_{key}_s{seed}.csv'),index=False)
json.dump(dict(key=key,FPP=float(T.FPP),NFPP=float(T.NFPP),seed=seed,sectors=secs,n_sectors=len(T.pix_coords),background_skipped=skipped,
               log_tail=L[-1500:]),open(os.path.expanduser(f'~/work/out/tri/tri_{key}_s{seed}.json'),'w'),indent=1)
