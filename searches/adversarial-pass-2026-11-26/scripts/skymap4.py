import sys, json, numpy as np; sys.path.insert(0,'/mnt/project-files/shared-data'); sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import lccache as lc, apdepth as A, skymap as SM
tic=235057120; base=dict(kind='periodic',P=13.174281238060736,t0=3699.28528,dur=3.066/24)
g=lc.gaia_for_tic(tic); cuts=lc.tesscut(tic)
def zones(eph):
    rows=[]
    for s,p in sorted(cuts.items()):
        r=SM.pixmaps(p,eph,g,0.75)
        if r is None: continue
        D,E,dx,dy=r
        Z=dict(core=np.hypot(dx,dy)<32,east=(dx>31)&(dx<75)&(np.abs(dy)<32),west=(dx<-31)&(dx>-75)&(np.abs(dy)<32),north=(dy>31)&(dy<75)&(np.abs(dx)<32),south=(dy<-31)&(dy>-75)&(np.abs(dx)<32))
        rows.append([np.nansum(D[m]) for m in Z.values()]+[np.sqrt(np.nansum(E[m]**2)) for m in Z.values()])
    R=np.array(rows); v,e=R[:,:5],R[:,5:]; m=np.zeros(5); s=np.zeros(5)
    for j in range(5):   # robust: drop sectors > 6 robust sigma from the sector median, then weight by 1/error^2
        med=np.median(v[:,j]); mad=1.4826*np.median(np.abs(v[:,j]-med)); k=np.abs(v[:,j]-med)<=6*max(mad,np.median(e[:,j]))
        w=1/e[k,j]**2; m[j]=(v[k,j]*w).sum()/w.sum(); s[j]=1/np.sqrt(w.sum())
    return m, s, np.median(v,axis=0), len(R)
out={}
for ph in (0.0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9):
    e=dict(base); e['t0']=base['t0']+ph*base['P']; m,s,med,n=zones(e); out[ph]=(m.tolist(),s.tolist(),med.tolist(),n)
    print('phase %.1f n=%d  core %+.2f  east %+.2f  west %+.2f  north %+.2f  south %+.2f   (white errs: %s)'%(ph,n,*m,' '.join('%.2f'%x for x in s)),flush=True)
json.dump(out,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','data','skymap_null_phases_235057120.json'),'w'))
N=np.array([out[p][0] for p in out if p!=0.0]); print('null-phase scatter per zone (std over 9 phases): core %.2f east %.2f west %.2f north %.2f south %.2f'%tuple(N.std(0))); print('null-phase mean:',N.mean(0).round(2))
