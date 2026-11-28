"""Photodynamical model of a hierarchical triple: N-body (rebound, IAS15) -> inner-pair state at each eclipse
window -> Kepler propagation inside the window -> eclipse fluxes. Observer on +z; sky plane = x,y.
Units: AU, day, Msun."""
import os; WORK=os.environ.get('T3_WORK','work')   # scratch folder for inputs/outputs (see ../README.md)
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, rebound
from ecl import blocked_fraction as bf
G=2.959122082855911e-4; C=173.144632674; RSUN=0.00465046726
TREF=2680.0
NAMES=['m1','m2','m3','P1','Tc1','h1','k1','i1','P2','Tp2','h2','k2','i2','O2','R1','R2','fr','l3']
# h=sqrt(e) sin w, k=sqrt(e) cos w ; angles in degrees ; fr = flux2/flux1 (TESS band); l3 = third-light fraction

def kepE(M,e):
    E=M+e*np.sin(M)
    for _ in range(12):
        E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E

def build(p):
    d=dict(zip(NAMES,p))
    e1=d['h1']**2+d['k1']**2; w1=np.arctan2(d['h1'],d['k1'])
    e2=d['h2']**2+d['k2']**2; w2=np.arctan2(d['h2'],d['k2'])
    # mean anomaly of inner orbit at TREF from time of primary conjunction (star 2 in front: w+nu=pi/2)
    nu=np.pi/2-w1; Ec=2*np.arctan2(np.sqrt(1-e1)*np.sin(nu/2),np.sqrt(1+e1)*np.cos(nu/2)); Mc=Ec-e1*np.sin(Ec)
    M1=Mc+2*np.pi*(TREF-d['Tc1'])/d['P1']
    M2=2*np.pi*(TREF-d['Tp2'])/d['P2']
    sim=rebound.Simulation(); sim.G=G; sim.t=TREF; sim.integrator='whfast'; sim.dt=0.1
    sim.add(m=d['m1'])
    sim.add(m=d['m2'],P=d['P1'],e=e1,inc=np.radians(d['i1']),Omega=0.0,omega=w1,M=M1)
    sim.add(m=d['m3'],P=d['P2'],e=e2,inc=np.radians(d['i2']),Omega=np.radians(d['O2']),omega=w2,M=M2)
    sim.move_to_com()
    return sim,d

def states(p,cen):
    """inner relative state (r2-r1, v2-v1) and inner-COM z, vz at each time in cen (sorted)."""
    sim,d=build(p)
    n=len(cen); R=np.zeros((n,3)); V=np.zeros((n,3)); Z=np.zeros(n); VZ=np.zeros(n)
    i0=np.searchsorted(cen,TREF)
    def grab(s,j):
        a,b=s.particles[0],s.particles[1]
        R[j]=(b.x-a.x,b.y-a.y,b.z-a.z); V[j]=(b.vx-a.vx,b.vy-a.vy,b.vz-a.vz)
        mt=a.m+b.m; Z[j]=(a.m*a.z+b.m*b.z)/mt; VZ[j]=(a.m*a.vz+b.m*b.vz)/mt
    s2=sim.copy()
    for j in range(i0,n):
        sim.integrate(cen[j]); grab(sim,j)
    for j in range(i0-1,-1,-1):
        s2.integrate(cen[j]); grab(s2,j)
    return R,V,Z,VZ,d

def propagate(R,V,mu,dt):
    """Kepler-propagate states R,V (n,3) by dt (n,) -> positions (n,3)."""
    r=np.linalg.norm(R,axis=1); v2=(V*V).sum(1)
    a=1/(2/r-v2/mu); n=np.sqrt(mu/a**3)
    rv=(R*V).sum(1)
    ecE=1-r/a; esE=rv/np.sqrt(mu*a)
    e=np.hypot(ecE,esE); E0=np.arctan2(esE,ecE); M=E0-esE+n*dt
    E=kepE(M,e); dE=E-E0
    f=1-a/r*(1-np.cos(dE)); g=dt+(np.sin(dE)-dE)/n
    return f[:,None]*R+g[:,None]*V

class Model:
    def __init__(self,win=WORK+'/windows.npz',u=(0.30,0.27)):
        z=np.load(win); self.t,self.f,self.e,self.w=z['t'],z['f'],z['e'],z['w']
        self.cen,self.typ,self.k,self.sec=z['cen'],z['typ'],z['k'],z['sec']; self.u=u
    def geometry(self,p,t=None,w=None):
        t=self.t if t is None else t; w=self.w if w is None else w
        R,V,Z,VZ,d=states(p,self.cen)
        dt0=t-self.cen[w]
        dt=dt0+(Z[w]+VZ[w]*dt0)/C
        X=propagate(R[w],V[w],G*(d['m1']+d['m2']),dt)
        return X,d
    def flux(self,p,t=None,w=None):
        X,d=self.geometry(p,t,w)
        sep=np.hypot(X[:,0],X[:,1])/RSUN
        l1=(1-d['l3'])/(1+d['fr']); l2=l1*d['fr']
        fl=np.ones(len(sep)); front2=X[:,2]>0
        if front2.any(): fl[front2]-=l1*bf(sep[front2],d['R2'],d['R1'],*self.u)
        if (~front2).any(): fl[~front2]-=l2*bf(sep[~front2],d['R1'],d['R2'],*self.u)
        return fl
    def resid(self,p):
        return (self.f-self.flux(p))/self.e
    def conj(self,p):
        """per window: mid-eclipse time (observed frame), sky separation (Rsun) and sky speed (Rsun/d) at minimum separation"""
        R,V,Z,VZ,d=states(p,self.cen); mu=G*(d['m1']+d['m2'])
        dt=np.zeros(len(self.cen))
        for _ in range(6):
            h=1e-4
            X0=propagate(R,V,mu,dt); X1=propagate(R,V,mu,dt+h); Xm=propagate(R,V,mu,dt-h)
            Vs=(X1-Xm)/(2*h); As=(X1-2*X0+Xm)/h**2
            f=X0[:,0]*Vs[:,0]+X0[:,1]*Vs[:,1]
            fp=Vs[:,0]**2+Vs[:,1]**2+X0[:,0]*As[:,0]+X0[:,1]*As[:,1]
            dt=dt-f/fp
        X0=propagate(R,V,mu,dt); X1=propagate(R,V,mu,dt+1e-4)
        b=np.hypot(X0[:,0],X0[:,1])/RSUN; vs=np.hypot(X1[:,0]-X0[:,0],X1[:,1]-X0[:,1])/1e-4/RSUN
        # system time cen+dt -> observed time: t_obs = t_sys - z/c  (to first order)
        tobs=self.cen+dt-(Z+VZ*dt)/C
        return tobs,b,vs,X0[:,2]>0
