"""Two figures for the README: the fold (raw and with the binary removed) at 2.835 d, and the eclipse times."""
import numpy as np, json, os, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(H,'..','data'); F=os.path.join(H,'..','figures')
P=0.2577053; z=np.load(os.path.join(D,'spoc2min.npz')); t,f,res=z['t'],z['f'],z['res']
fig,ax=plt.subplots(1,2,figsize=(10,3.6))
for a,y,ttl in ((ax[0],f,'TESS light, folded at 2.835 d'),(ax[1],res,'same, after removing the 0.2577-d binary')):
    ph=(t/(11*P))%1; nb=300; b=(ph*nb).astype(int); m=np.array([np.nanmedian(y[b==i]) for i in range(nb)])
    a.plot(ph[::40],y[::40],',',color='0.7'); a.plot((np.arange(nb)+.5)/nb,m,'k-',lw=1)
    a.set_title(ttl,fontsize=10); a.set_xlabel('phase (fraction of 2.835 d)')
ax[0].set_ylabel('relative brightness'); ax[1].set_ylim(-0.02,0.02)
plt.tight_layout(); plt.savefig(os.path.join(F,'fold_2835.png'),dpi=110)
S=json.load(open(os.path.join(D,'eclipse_timing_summary.json')))
r=S['rows']; tt=np.array([x['tmid_btjd'] for x in r]); y=np.array([x['oc_mean_s'] for x in r]); h=np.array([x['half_pri_minus_sec_s'] for x in r])
yr=2014+(tt+2457000-2456658.5)/365.25
plt.figure(figsize=(7,3.6)); plt.errorbar(yr,y/60,yerr=np.hypot(h,[x['err_s'] for x in r])/60,fmt='o',ms=4,color='C0')
plt.xlabel('year'); plt.ylabel('eclipse early (-) / late (+), minutes'); plt.title('BB Men: eclipse times vs a steady 0.2577053-d clock',fontsize=10)
plt.tight_layout(); plt.savefig(os.path.join(F,'eclipse_times.png'),dpi=110)
