import numpy as np, pandas as pd
from scipy.optimize import least_squares
T0=1500.
def kepler(M,ec):
    E=M.copy()
    for _ in range(30): E=E-(E-ec*np.sin(E)-M)/(1-ec*np.cos(E))
    return E
def ltte(t,P2,tp,A,ec,w):
    M=2*np.pi*(t-tp)/P2; E=kepler(np.mod(M,2*np.pi),ec); v=2*np.arctan2(np.sqrt(1+ec)*np.sin(E/2),np.sqrt(1-ec)*np.cos(E/2))
    return A*((1-ec**2)/(1+ec*np.cos(v))*np.sin(v+w)+ec*np.sin(w))
def model(p,Tm):
    P2,tp,A,ec,w,c0,c1=p; return c0+c1*(Tm-T0)+ltte(Tm,P2,tp,A,ec,w)
def res(p,Tm,ym,em): return (ym-model(p,Tm))/em
def fitbest(Tm,ym,em,P2grid=np.exp(np.linspace(np.log(2000),np.log(30000),24)),pmax=60000):
    out=[]
    for P2 in P2grid:
        bb=None
        for ec in [0.05,0.35,0.7]:
            for w in np.linspace(-3,3,4):
                for tp in np.linspace(0,P2,3,endpoint=False):
                    try: s=least_squares(res,[P2,T0+tp,30,ec,w,0,-0.03],args=(Tm,ym,em),bounds=([P2*0.999,-1e6,0,0,-10,-1e4,-10],[P2*1.001,1e6,5000,0.95,10,1e4,10]),max_nfev=200)
                    except Exception as ex: continue
                    if bb is None or s.cost<bb.cost: bb=s
        out.append((P2,2*bb.cost,bb.x))
    P2,c,x=min(out,key=lambda z:z[1])
    s=least_squares(res,x,args=(Tm,ym,em),bounds=([1000,-1e6,0,0,-10,-1e4,-10],[pmax,1e6,5000,0.95,10,1e4,10]),max_nfev=2000)
    return s.x,2*s.cost,out
def data():
    D=pd.read_csv('oc_all.csv'); return D,D['T'].values,D.oc.values,D.e.values
