"""Closer look at Gaia-TROI-01188 (TIC 110107016): fold at Gaia P and 2P, phase of dips, odd/even, secondary."""
import sys, numpy as np, pandas as pd
sys.path.insert(0,'scripts')
from transit import periodic, data
import s02_search as S
tic=110107016; P=3.53045; D=0.076
L,src=S.load(tic); st=data.star(tic,gaia=False); print(src, st)
t,f,sd,info=periodic.prep(L,invert=False,star=st); print(len(t), t.min(), t.max())
def fold(P, c, D=D):
    ph=((t-c)/P+0.5)%1-0.5; return ph
# find best phase at P
nb=400; best=None
for c in np.linspace(0,P,nb,endpoint=False):
    d=np.abs(((t-c)/P+0.5)%1-0.5)*P<D/2
    if d.sum()<10: continue
    dep=1-np.median(f[d]); snr=dep/(np.std(f[~d])/np.sqrt(d.sum()))
    if best is None or snr>best[0]: best=(snr,dep,c,d.sum())
print('best',best); c=best[2]
ph=((t-c)/P)%1.0  # 0 = primary dip
def box(lo,hi,Pp=P): 
    m=(((t-c)/Pp+0.5)%1-0.5); 
    return m
# depth at phase 0 and 0.5
for name,ph0 in (('primary',0),('secondary(0.5)',0.5)):
    d=np.abs(((t-c)/P-ph0+0.5)%1-0.5)*P<D/2
    print(name, d.sum(), 'depth ppm', round((1-np.median(f[d]))*1e6), '+-', round(np.std(f[~d])/np.sqrt(d.sum())*1e6))
# odd/even at P: cycle number
n=np.round((t-c)/P).astype(int); d=np.abs((t-c)-n*P)<D/2
for par in (0,1):
    m=d&(n%2==par); print('parity',par,m.sum(),'depth ppm',round((1-np.median(f[m]))*1e6), '+-', round(np.std(f[~d])/np.sqrt(m.sum())*1e6))
# number of individual dips seen and depth each
print('n cycles with dip points', len(set(n[d])))
# shape: binned fold phase -0.05..0.05
x=((t-c)/P+0.5)%1-0.5
bins=np.linspace(-0.08,0.08,17)
for a,b in zip(bins[:-1],bins[1:]):
    m=(x>=a)&(x<b); print(f'{a:+.3f}',m.sum(), round((1-np.median(f[m]))*1e6) if m.sum() else None)
