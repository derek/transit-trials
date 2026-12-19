import csv,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D='/mnt/project-files/dr4-explore/728670102601913728/'
g=list(csv.DictReader(open(D+'dl_EPOCH_PHOTOMETRY.csv')))
G=np.array([float(r['g_mag']) for r in g]); T=np.array([float(r['g_obs_time'])+55197 for r in g])
bp=np.array([float(r['bp_mag']) if r['bp_mag'] else np.nan for r in g]); rp=np.array([float(r['rp_mag']) if r['rp_mag'] else np.nan for r in g])
ok=np.isfinite(bp)&np.isfinite(rp); c=(bp-rp)[ok]; GG=G[ok]
A=np.polyfit(c,GG,1); print('Gaia: dG/d(BP-RP) = %.1f (interstellar dust would give ~2.0-2.7); n=%d'%(A[0],ok.sum()))
dBP=bp[ok]-np.nanmin(bp); dRP=rp[ok]-np.nanmedian(rp[ok][GG<14.8]); dBPb=bp[ok]-np.nanmedian(bp[ok][GG<14.8])
m=GG>15.2; print('A_BP/A_RP median in dips: %.2f (ISM ~1.6-1.7)'%np.median(dBPb[m]/dRP[m]))
z=list(csv.DictReader(open(D+'ztf_lightcurve.csv')))
zg=np.array([(float(r['mjd']),float(r['mag'])) for r in z if r['filtercode']=='zg']); zr=np.array([(float(r['mjd']),float(r['mag'])) for r in z if r['filtercode']=='zr'])
pairs=[]
for t,mg in zg:
    j=np.argmin(abs(zr[:,0]-t))
    if abs(zr[j,0]-t)<0.15: pairs.append((mg-15.235,zr[j,1]-14.665))
pairs=np.array(pairs); mm=pairs[:,1]>0.3
print('ZTF same-night pairs',len(pairs),'in dip',mm.sum(),'A_g/A_r: ',np.round(pairs[mm,0]/pairs[mm,1],2).tolist(),'(ISM ~1.4)')
# WISE
def load(fn,c1,c2):
    o=[]
    for r in csv.DictReader(open(fn)):
        try:o.append((float(r['mjd']),float(r[c1]),float(r[c2])))
        except:pass
    return np.array(o)
w=np.vstack([load(D+'allwise_mep.csv','w1mpro_ep','w2mpro_ep'),load(D+'neowise.csv','w1mpro','w2mpro')])
fig,ax=plt.subplots(3,1,figsize=(12,10))
ax[0].plot(T,G-14.76,'o',ms=4,label='Gaia DR4 G'); ax[0].plot(zr[:,0],zr[:,1]-14.665,'s',ms=4,color='r',label='ZTF r'); ax[0].plot(zg[:,0],zg[:,1]-15.235,'^',ms=4,color='g',label='ZTF g')
ax[0].invert_yaxis(); ax[0].set_ylabel('magnitudes fainter than normal'); ax[0].legend(); ax[0].set_title('Gaia DR4 728670102601913728 / TIC 165281735: visible-light dimming 2014-2025'); ax[0].set_xlabel('MJD')
ax[1].plot(w[:,0],w[:,1],'.',label='WISE W1 (3.4 micron)'); ax[1].plot(w[:,0],w[:,2],'.',label='WISE W2 (4.6 micron)'); ax[1].invert_yaxis(); ax[1].legend(); ax[1].set_ylabel('infrared mag'); ax[1].set_xlabel('MJD'); ax[1].set_title('Infrared (WISE/NEOWISE) 2010-2024')
ax[2].plot(c,GG,'o'); xx=np.linspace(c.min(),c.max(),10); ax[2].plot(xx,np.polyval(A,xx),'-',label='fit slope %.1f'%A[0]); ax[2].plot(xx,14.76+2.3*(xx-0.95),'--',label='ordinary interstellar dust (slope ~2.3)'); ax[2].invert_yaxis(); ax[2].set_xlabel('Gaia colour BP-RP (redder to the right)'); ax[2].set_ylabel('G mag'); ax[2].legend(); ax[2].set_ylim(17.5,14.5)
plt.tight_layout(); plt.savefig(D+'dimming_summary.png',dpi=85)
# SED excess
import math
h=6.626e-34;cc=3e8;k=1.381e-23
def B(lam,T): return 1/lam**5/(math.exp(h*cc/(lam*k*T))-1)
# photosphere-normalised excess ratios: W1 (K-W1 0.13 vs 0.05 photosphere), W2, W3
K=13.111; W1=12.99; W2=12.78; W3=10.855
ex={'W1':10**(0.4*(K-W1-0.05))-1,'W2':10**(0.4*(K-W2-0.03))-1,'W3':10**(0.4*(K-W3-0.05))-1}
print('excess over star (fraction of star flux in band):',{a:round(b,2) for a,b in ex.items()})
lam={'W1':3.35e-6,'W2':4.6e-6,'W3':11.6e-6}; Ts=5400
best=None
for Td in range(200,1600,10):
    # ratio dust/star in band = f * B(lam,Td)/B(lam,Ts) ; fit f using W2 & W3 least squares in log
    r={b:B(lam[b],Td)/B(lam[b],Ts) for b in lam}
    lf=np.mean([math.log(ex[b]/r[b]) for b in ('W2','W3')])
    chi=sum((math.log(ex[b]/r[b])-lf)**2 for b in ('W1','W2','W3') if ex[b]>0)
    if best is None or chi<best[0]: best=(chi,Td,math.exp(lf))
chi,Td,f=best
print('single blackbody dust: T ~%d K, area factor %.0f, L_dust/L_star ~ %.3f'%(Td,f,f*(Td/Ts)**4))
# kinematics
plx=1.2305+0.06; d=1000/plx; pm=14.98
print('distance ~%.0f pc; tangential speed %.0f km/s; height above plane %.0f pc; abs G mag %.1f'%(d,4.74*pm/1000*d,d*math.sin(math.radians(57.7)),14.76-5*math.log10(d/10)-0.3))
