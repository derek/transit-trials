import numpy as np, search
from scipy.optimize import curve_fit
t,f,h=search.load(search.bytic[64143376]); o=np.argsort(t); t,f=t[o],f[o]
fd=f/search.median_filter(f,size=145,mode='nearest')
# find dips: points < 0.985, group
m=fd<0.985; idx=np.where(m)[0]; groups=np.split(idx,np.where(np.diff(idx)>5)[0]+1)
g=lambda x,a,mu,s,c: c-a*np.exp(-0.5*((x-mu)/s)**2)
T=[];D=[]
for gr in groups:
    if len(gr)<3: continue
    tc=t[gr][np.argmin(fd[gr])]; w=np.abs(t-tc)<0.3
    try:
        p,cv=curve_fit(g,t[w],fd[w],p0=[0.03,tc,0.04,1]); T.append(p[1]); D.append(p[0]); print(f"{p[1]:.4f} depth={p[0]:.4f} sig={p[2]*24:.2f}h ±{np.sqrt(cv[1,1])*1440:.1f}min")
    except Exception as e: pass
T=np.array(T); print(np.diff(T))
