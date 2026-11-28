import numpy as np,json,sys,srchk,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, vet
tic=int(sys.argv[1]); P0=float(sys.argv[2])
o=vet.vet(tic,P0); P,t0,D=o['P'],o['t0'],o['dur_h']/24
t,f,sd=srchk.prep(f'lcs/{tic}.npz')
ph=((t-t0)/P+0.5)%1-0.5
fig,ax=plt.subplots(3,1,figsize=(9,10))
x=ph*P*24; m=np.abs(x)<5*o['dur_h']
b=np.round(x[m]/0.25); u,iv=np.unique(b,return_inverse=True); c=np.bincount(iv)
ax[0].plot(x[m],(f[m]-1)*1e6,',',alpha=.3,color='gray'); ax[0].plot(np.bincount(iv,x[m])/c,(np.bincount(iv,f[m])/c-1)*1e6,'o-',ms=3)
ax[0].set_ylim(-4*o['depth_ppm'],3*o['depth_ppm']); ax[0].set_xlabel('hours from mid-transit'); ax[0].set_title(f"TIC {tic} P={P:.5f} depth {o['depth_ppm']:.0f} ppm SNR {o['snr']:.1f}")
nb=200; bb=np.floor((ph+0.5)*nb).astype(int); cc=np.bincount(bb,minlength=nb)
ax[1].plot((np.arange(nb)+.5)/nb-.5,(np.bincount(bb,f,nb)/np.maximum(cc,1)-1)*1e6,'.-'); ax[1].set_xlabel('phase'); ax[1].set_ylim(-2*o['depth_ppm'],o['depth_ppm'])
ep=np.round((t-t0)/P); intr=np.abs(ph*P)<D/2
E=[(e,(1-np.mean(f[intr&(ep==e)]))*1e6) for e in np.unique(ep[intr]) if (intr&(ep==e)).sum()>=3]
E=np.array(E); ax[2].plot(E[:,0],E[:,1],'o'); ax[2].axhline(o['depth_ppm']); ax[2].set_xlabel('transit number'); ax[2].set_ylabel('depth ppm')
plt.tight_layout(); plt.savefig(f'fig_{tic}.png',dpi=80)
print(json.dumps({k:o[k] for k in ['P','t0','dur_h','depth_ppm','snr','oot_chi2','sec05','sec05_e','sec','sec_ph','season_snr','rotP','rotPow','cen_shift']}))
