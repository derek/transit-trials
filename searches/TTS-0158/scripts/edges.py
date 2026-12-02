"""Edge test: a transiting brown dwarf (~1 Jupiter radius) on a 1.14 Rsun star dims it by ~0.45-1.0% with ~1-hour
ingress and egress, 8-14 h apart. The star's own 1.9-day flicker changes flux by at most ~0.1% per hour. So look
for a sharp drop AND a matching sharp rise 8-14 h later in the plain normalised light curve (no variability model
that could invent dips). Same code on the upside-down copy (null) and with planted dips (sensitivity)."""
import json, numpy as np
from transit import data
from planted import qlp_L, plant
TIC=401789773; H=1/24
def prep(L):
    g=(L['q']==0)&np.isfinite(L['f']); out=[]
    for s in np.unique(L['s'][g]):
        m=g&(L['s']==s); t=L['t'][m]; f=L['f'][m]/np.median(L['f'][m])
        b=np.floor((t-t.min())/(20/1440)).astype(int); n=b.max()+1
        c=np.bincount(b,minlength=n); sf=np.bincount(b,f,n)
        tb=t.min()+(np.arange(n)+.5)*20/1440; fb=np.where(c>0,sf/np.maximum(c,1),np.nan); out.append((int(s),tb,fb))
    return out
def side(tb,fb,a,b):
    m=(tb>=a)&(tb<b)&np.isfinite(fb); return (np.mean(fb[m]),m.sum()) if m.sum()>=3 else (np.nan,0)
def scan(L,sign=1):
    best=[]
    for s,tb,fb in prep(L):
        fb=1+sign*(fb-1)
        d=np.diff(fb); sig=1.4826*np.nanmedian(np.abs(d-np.nanmedian(d)))/np.sqrt(2)*np.sqrt(2/4)  # noise of a 4-bin mean difference
        for t1 in tb:
            pre,_=side(tb,fb,t1-1.5*H,t1-0.25*H); inn,_=side(tb,fb,t1+0.25*H,t1+1.5*H)
            if not np.isfinite(pre-inn): continue
            din=pre-inn
            if din<0.0015: continue
            for T in (8,10,12,14):
                t2=t1+T*H
                inn2,_=side(tb,fb,t2-1.5*H,t2-0.25*H); post,_=side(tb,fb,t2+0.25*H,t2+1.5*H)
                if not np.isfinite(post-inn2): continue
                mid,_=side(tb,fb,t1+1.5*H,t2-1.5*H)
                dout=post-inn2; depth=0.5*(pre+post)-mid if np.isfinite(mid) else np.nan
                score=min(din,dout)
                best.append((float(score),float(t1+T*H/2),T,float(din),float(dout),float(depth),s))
    best.sort(reverse=True); keep=[]
    for b in best:
        if all(abs(b[1]-k[1])>1 for k in keep): keep.append(b)
        if len(keep)>=40: break
    return keep
if __name__=='__main__':
    res={}
    for name,L in [('spoc',data.load(TIC,'tess-spoc')),('qlp89-90',qlp_L())]:
        r=scan(L); n=scan(L,-1); nullmax=n[0][0] if n else 0
        print(name,'real',[(round(x[0]*1e6),round(x[1],2),x[2],round(x[5]*1e6) if np.isfinite(x[5]) else None,x[6]) for x in r[:6]])
        print(name,'flip',[(round(x[0]*1e6),round(x[1],2),x[2],x[6]) for x in n[:6]])
        rs=np.random.default_rng(5); good=np.where((L['q']==0)&np.isfinite(L['f']))[0]; rec=[]
        for depth in (0.0045,0.0070):
            k=0
            for i in range(25):
                tc=float(L['t'][rs.choice(good)]); p=scan(plant(L,tc,depth=depth))
                hit=[x for x in p if abs(x[1]-tc)<0.25 and x[0]>nullmax]; k+=bool(hit); rec.append(dict(depth=depth,tc=tc,found=bool(hit)))
            print(name,'planted depth',depth,'found',k,'/25 above flipped max',round(nullmax*1e6),'ppm')
        res[name]=dict(real=r,null=n,nullmax=nullmax,planted=rec)
    json.dump(res,open('edges.json','w'),default=float)
