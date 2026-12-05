import sys, json, numpy as np
from scipy.optimize import minimize
sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts'); sys.path.insert(0,'/home/user/work/ep')
import bh_gb5 as G
from common import elements
exec(open('fit2.py').read().split('# step 1')[0])
f2=json.load(open('fit2.json')); p1=f2['p1']
def un(x):
    P1=np.exp(x[0]); e1=0.98/(1+np.exp(-x[1])); P2=np.exp(x[3]); e2=0.98/(1+np.exp(-x[4]))
    return (P1,e1,x[2]*P1/(2*np.pi)),(P2,e2,x[5]*P2/(2*np.pi))
def f(x): 
    a,b=un(x); return two(d,a,b)[0]
x0=[np.log(p1[0]),np.log(p1[1]/(0.98-p1[1])),p1[2]*2*np.pi/p1[0],np.log(17.44),np.log(0.3/0.68),0.0]
best=None
for ph in np.linspace(0,2*np.pi,16,endpoint=False):
    x=list(x0); x[5]=ph
    r=minimize(f,x,method='Nelder-Mead',options=dict(xatol=1e-9,fatol=1e-9,maxiter=6000))
    r=minimize(f,r.x,method='Nelder-Mead',options=dict(xatol=1e-10,fatol=1e-10,maxiter=6000))
    if best is None or r.fun<best.fun: best=r
a,b=un(best.x); chi,beta,res=two(d,a,b)
print('joint 2-orbit fit: outer P=%.3f e=%.3f | inner P=%.4f e=%.3f | chi2=%.1f dof~%d'%(a[0],a[1],b[0],b[1],chi,n-17))
print('outer a0,incl,node,omega',[round(v,3) for v in elements(*beta[5:9])]); print('inner a0,incl,node,omega',[round(v,3) for v in elements(*beta[9:13])]); print('plx',beta[4])
r_mas=res*d['sig']; print('rms resid %.3f mas'%np.sqrt(np.mean(r_mas**2)))
# periodogram of residuals (with the 2 orbits removed) for a third periodicity
mod=d['w']-r_mas
def third(P):
    dd=dict(d); dd['w']=r_mas
    M=np.vstack([np.sin(2*np.pi*(d['t']-t_ref)/P)*np.cos(d['psi']),np.cos(2*np.pi*(d['t']-t_ref)/P)*np.cos(d['psi']),np.sin(2*np.pi*(d['t']-t_ref)/P)*np.sin(d['psi']),np.cos(2*np.pi*(d['t']-t_ref)/P)*np.sin(d['psi'])]).T
    w=1/d['sig']; bb,*_=np.linalg.lstsq(M*w[:,None],r_mas*w,rcond=None); rr=r_mas*w-(M*w[:,None])@bb; return float(rr@rr)
c0=float(((r_mas/d['sig'])**2).sum())
Ps=1/np.linspace(1/1500,1/2.5,6000); g=np.array([c0-third(P) for P in Ps]); o=np.argsort(-g); pk=[]
for j in o:
    if all(abs(1/Ps[j]-1/Ps[k])>0.003 for k in pk): pk.append(j)
    if len(pk)>=5: break
print('residual periodogram: baseline chi2 %.1f; top gains:'%c0,[(round(float(Ps[j]),2),round(float(g[j]),1)) for j in pk])
big=np.argsort(-np.abs(r_mas/d['sig']))[:5]; print('largest residuals (mas):',[(round(float(d['t'][i]+0),1),round(float(r_mas[i]),2)) for i in big])
json.dump(dict(outer=a,inner=b,chi=chi,beta=beta.tolist()),open('fit3.json','w'))
