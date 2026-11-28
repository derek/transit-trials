from base import *
import json
from scipy.optimize import least_squares
ts=pd.read_csv('tess_shift.csv'); ts=ts.rename(columns={'sec':'secoc'})
# one point per ~sector: group by rounded T (27-d windows); prefer spoc2min > tess-spoc > qlp
ts['win']=np.round(ts['T']/27.0)
pref={'spoc2min':0,'tess-spoc':1,'qlp':2}; ts['p']=ts.src.map(pref)
sel=ts.sort_values('p').groupby('win').first().reset_index()
# cross-pipeline scatter per window as a realistic error
sp=ts.groupby('win')['both'].agg(['std','count']).reset_index()
print('cross-pipeline sd median (min):',sp['std'].median())
tess=pd.DataFrame(dict(src='tess-'+sel.src,T=sel['T'],oc=sel['both'],e=np.fmax(sel['both_e'],0.3)))
asas=pd.read_csv('asas_bins.csv'); asas=pd.DataFrame(dict(src='asas3',T=asas['T'],oc=asas.oc_min,e=asas.e_min))
D=pd.concat([asas,tess]).sort_values('T').reset_index(drop=True); D.to_csv('oc_all.csv',index=False)
T=D['T'].values; y=D.oc.values; e=D.e.values; T0=1500.
def lin(deg):
    X=np.vstack([(T-T0)**k for k in range(deg+1)]).T/e[:,None]; c,*_=np.linalg.lstsq(X,y/e,rcond=None); r=(y-X@c*e)/e; return c,np.sum(r**2)
for d in [1,2,3]:
    c,ch=lin(d); print('poly',d,'chi2',round(ch,1),'n',len(y),'coef',c)
def kepler(M,ec):
    E=M.copy()
    for _ in range(30): E=E-(E-ec*np.sin(E)-M)/(1-ec*np.cos(E))
    return E
def ltte(t,P2,tp,A,ec,w):
    M=2*np.pi*(t-tp)/P2; E=kepler(np.mod(M,2*np.pi),ec); v=2*np.arctan2(np.sqrt(1+ec)*np.sin(E/2),np.sqrt(1-ec)*np.cos(E/2))
    return A*((1-ec**2)/(1+ec*np.cos(v))*np.sin(v+w)+ec*np.sin(w))
def res(p,Tm=T,ym=y,em=e):
    P2,tp,A,ec,w,c0,c1=p; return (ym-(c0+c1*(Tm-T0)+ltte(Tm,P2,tp,A,ec,w)))/em
best=[]
for P2 in np.exp(np.linspace(np.log(1500),np.log(30000),40)):
    bb=None
    for ec in [0.05,0.3,0.6,0.85]:
        for w in np.linspace(-3,3,4):
            for tp in np.linspace(0,P2,4,endpoint=False):
                try: s=least_squares(res,[P2,T0+tp,30,ec,w,0,-0.05],bounds=([P2*0.999,-1e6,0,0,-10,-1e4,-10],[P2*1.001,1e6,5000,0.95,10,1e4,10]),max_nfev=300)
                except Exception: continue
                if bb is None or s.cost<bb.cost: bb=s
    best.append((P2,2*bb.cost,bb.x)); 
B=sorted(best,key=lambda x:x[1])
for P2,c,x in best: print('P2 %7.0f d (%5.1f yr) chi2 %8.1f A %6.1f e %.2f'%(P2,P2/365.25,c,x[2],x[3]))
P2,c,x=B[0]
s=least_squares(res,x,bounds=([1000,-1e6,0,0,-10,-1e4,-10],[60000,1e6,5000,0.95,10,1e4,10]),max_nfev=3000)
print('free best',s.x,'chi2',2*s.cost,'dof',len(y)-7)
json.dump(dict(grid=[(float(a),float(b)) for a,b,_ in best],best=list(map(float,s.x)),chi2=float(2*s.cost),n=len(y)),open('ltte_fit.json','w'),indent=1)
