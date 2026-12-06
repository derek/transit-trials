"""Plain Lomb-Scargle on TIC 92025383 (Gaia-TROI-01045): which short period is the strong real peak really?"""
import sys, numpy as np
sys.path.insert(0,'scripts')
from astropy.timeseries import LombScargle
from transit import periodic, data
import s02_search as S
L,src=S.load(92025383); st=data.star(92025383,gaia=False)
t,f,sd,info=periodic.prep(L,invert=False,star=st)
fr=np.linspace(0.3,30,60000); p=LombScargle(t,f).power(fr); i=np.argsort(p)[::-1][:1]
for k in i: print('best period d %.5f power %.3f'%(1/fr[k],p[k]), 'amp ppm', 2*np.std(f)*1e6)
