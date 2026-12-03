from analyse import *
import pickle
def gsearch(d,y,w,span,top=4):
    fr=np.arange(1/6000,1/5,1/(span*3)); res=[]
    for f in fr:
        Pt=1/f; bb=(1e30,None)
        for et in (0.0,0.5,0.8,0.95):
            for Tt in (np.linspace(0,Pt,8,endpoint=False) if et>0 else [0.0]):
                ch=solve(design(d,0,Pt,et,Tt),y,w)[1]
                if ch<bb[0]: bb=(ch,(Pt,et,Tt))
        res.append(bb)
    chis=np.array([r[0] for r in res])
    # pick local minima, refine top ones
    idx=[i for i in range(len(chis)) if (i==0 or chis[i]<=chis[i-1]) and (i==len(chis)-1 or chis[i]<=chis[i+1])]
    idx=sorted(idx,key=lambda i:chis[i])[:top]
    out=[]
    for i in idx:
        x0=list(res[i][1]); x0[1]=min(x0[1],0.9)
        r=minimize(nll,x0,args=(d,y,w),method='Nelder-Mead',options=dict(xatol=1e-4,fatol=1e-3,maxiter=3000))
        out.append((r.fun,*r.x))
    out.sort(); return out
def sub(d,m): return d[m]
def run2(c):
    o,p,d=load(c); y=d['centroid_pos_al_mas']; w=1/d['centroid_pos_error_al_mas']
    t=d['time_days_since_J2010']; span=t.max()-t.min()
    full=gsearch(d,y,w,span)
    visit=np.cumsum(np.r_[1,np.diff(t)>1.0]); half=(visit%2==0)
    halves=[]
    for m in (half,~half):
        dd=d[m]; g=gsearch(dd,dd['centroid_pos_al_mas'],1/dd['centroid_pos_error_al_mas'],span,top=3)
        chi,P,e,Tp=g[0]
        th,_,Aw=solve(design(dd,0,P,e,Tp),dd['centroid_pos_al_mas'],1/dd['centroid_pos_error_al_mas'])
        a0,_=ti2campbell(*th[5:])
        halves.append(dict(P=P,e=e,a0=a0,plx=th[4],chi=chi,n=int(m.sum())))
    return dict(full=full,halves=halves)
if __name__=='__main__':
    cs=sys.argv[1:]; out={}
    for c in cs:
        out[c]=run2(c); print(c,[(round(f[0],1),round(f[1],1),round(f[2],2)) for f in out[c]['full']],[(round(h['P'],1),round(h['a0'],3)) for h in out[c]['halves']],flush=True)
    pickle.dump(out,open('rob_'+cs[0]+'.pkl','wb'))
