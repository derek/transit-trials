"""Figure for the paper: line profile in the four GALAH bands with the two-star fit."""
import sys; sys.path.insert(0,'.')
import json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import line_profile as LP
C=json.load(open('ccf_fit.json'))
fig,ax=plt.subplots(1,4,figsize=(13,3.3),sharey=True)
names=dict(B='blue (4713-4902 Å)',V='green (5649-5873 Å)',R='red (6478-6737 Å)',I='infrared (7585-7887 Å)')
for i,F in enumerate("BVRI"):
    a,b=LP.grid(F); cc=LP.xc(a,b); ac=LP.xc(b,b); vs=LP.vs; m=np.abs(vs-22)<110
    def comp(v0,sig,amp):
        k=np.exp(-0.5*(np.arange(-80,81)*LP.dv/max(sig,0.3))**2); k/=k.sum()
        return amp*np.interp(vs-v0,vs,np.convolve(ac,k,mode='same'))
    p=C[F]['fits']['2']['p']
    ax[i].plot(vs[m],cc[m],'k.',ms=3,label='spectrum')
    ax[i].plot(vs[m],(comp(*p[0:3])+comp(*p[3:6])+p[6])[m],'r-',lw=1.2,label='two stars')
    ax[i].plot(vs[m],(comp(*p[0:3])+p[6])[m],'C0--',lw=0.8); ax[i].plot(vs[m],(comp(*p[3:6])+p[6])[m],'C1--',lw=0.8)
    ax[i].axvline((p[0]+p[3])/2,color='grey',ls=':',lw=0.8)
    ax[i].set_title(names[F],fontsize=9); ax[i].set_xlabel('velocity (km/s)')
ax[0].set_ylabel('line strength (cross-correlation)'); ax[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig('../figures/TIC167304040_line_profile.png',dpi=130)
