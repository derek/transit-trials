"""Look at the one strong real peak (TIC 92025383, Gaia-TROI-01045): binned fold at the peak period, at twice it, and
odd/even depths; also a plain lomb-scargle for a sinusoid check."""
import sys, numpy as np, pandas as pd, json
sys.path.insert(0,'scripts')
from transit import periodic, data
import s02_search as S
tic=int(sys.argv[1]); P=float(sys.argv[2])
L,src=S.load(tic); st=data.star(tic,gaia=False)
t,f,sd,info=periodic.prep(L,invert=False,star=st)
print(src,len(t),np.std(f),np.ptp(t))
for PP in (P,2*P):
    ph=(t/PP)%1; b=np.linspace(0,1,41); idx=np.digitize(ph,b)-1
    m=[np.median(f[idx==i]) for i in range(40)]
    print('P=%.4f'%PP,' '.join('%+.0f'%((x-1)*1e6/100) for x in m),'(x100 ppm)')
