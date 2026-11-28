"""Long-term behaviour of the best-fit system: (a) eclipse depths 1990-2060, (b) 30,000 years of the inner
orbit's shape and tilt (point masses, Newtonian gravity only: no tides or relativity)."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, photodyn as PD, rebound
from ecl import blocked_fraction as bf
best=json.load(open(WORK+'/fit_best.json')); p=[best[n] for n in PD.NAMES]; d=dict(zip(PD.NAMES,p))
u=(0.47,0.19); l1=(1-d['l3'])/(1+d['fr']); l2=l1*d['fr']
def depths(times):
    """depth of both eclipses for the orbit starting nearest each time"""
    out=[]
    for direction in (1,-1):
        sim,_=PD.build(p)
        for T in (times[times>=PD.TREF] if direction>0 else times[times<PD.TREF][::-1]):
            sim.integrate(T); a,b=sim.particles[0],sim.particles[1]
            o=b.orbit(primary=a); P=o.P
            tt=np.linspace(0,P,4000); M=o.M+2*np.pi*tt/P; E=PD.kepE(np.mod(M,2*np.pi),o.e)
            f=2*np.arctan2(np.sqrt(1+o.e)*np.sin(E/2),np.sqrt(1-o.e)*np.cos(E/2)); r=o.a*(1-o.e*np.cos(E))
            cO,sO,ci,si=np.cos(o.Omega),np.sin(o.Omega),np.cos(o.inc),np.sin(o.inc); th=o.omega+f
            x=r*(cO*np.cos(th)-sO*np.sin(th)*ci); y=r*(sO*np.cos(th)+cO*np.sin(th)*ci); z=r*np.sin(th)*si
            sep=np.hypot(x,y)/PD.RSUN
            front=z>0
            dp=(l1*bf(sep[front],d['R2'],d['R1'],*u)).max() if front.any() else 0
            ds=(l2*bf(sep[~front],d['R1'],d['R2'],*u)).max() if (~front).any() else 0
            c=sim.particles[2]; o2=c.orbit(primary=sim.com(first=0,last=2))
            out.append((T,dp,ds,np.degrees(o.inc),o.e,np.degrees(o.omega)))
    out=np.array(sorted(out)); return out
yrs=np.arange(1990,2060.01,0.25); T=(yrs-2000.0)*365.25+2451544.5-2457000.0
D=depths(T)
np.savetxt(WORK+'/depth_forecast.csv',np.c_[yrs,D[:,1:]],delimiter=',',header='year,primary_depth,secondary_depth,i1_deg,e1,omega1_deg',comments='',fmt='%.6f')
for y in (1995,2000,2005,2010,2015,2018.7,2022,2026,2030,2035,2040,2050,2060):
    j=np.argmin(np.abs(yrs-y)); print(y,'pri %.2f%%'%(100*D[j,1]),'sec %.2f%%'%(100*D[j,2]),'i1 %.2f e1 %.4f w1 %.2f'%tuple(D[j,3:]))
# (b) secular
sim,_=PD.build(p); sim.dt=0.2; rows=[]
def mutual(o1,o2): return np.degrees(np.arccos(np.cos(o1.inc)*np.cos(o2.inc)+np.sin(o1.inc)*np.sin(o2.inc)*np.cos(o1.Omega-o2.Omega)))
for yr in np.arange(0,30001,50):
    sim.integrate(PD.TREF+yr*365.25,exact_finish_time=0)
    a,b,c=sim.particles; o1=b.orbit(primary=a); o2=c.orbit(primary=sim.com(first=0,last=2))
    rows.append((yr,o1.e,np.degrees(o1.inc),mutual(o1,o2),o2.e,o1.a,o2.a))
R=np.array(rows); np.savetxt(WORK+'/secular.csv',R,delimiter=',',header='years_from_2022,e1,i1_deg,mutual_deg,e2,a1_AU,a2_AU',comments='',fmt='%.6f')
print('e1 range',R[:,1].min(),R[:,1].max(),'mutual range',R[:,3].min(),R[:,3].max(),'e2 range',R[:,4].min(),R[:,4].max(),'a2 range',R[:,6].min(),R[:,6].max())
pk=np.where((R[1:-1,1]>R[:-2,1])&(R[1:-1,1]>R[2:,1]))[0]+1; print('e1 maxima at years',R[pk,0][:8])
