import numpy as np, csv, datetime as dt, json
D='/mnt/project-files/dr4-explore/728670102601913728/'
# ---- load nightly points, all surveys
pts=[]
for r in csv.DictReader(open(D+'combined_dimming.csv')):
    pts.append((float(r['mjd']),float(r['dmag_below_baseline']),'Gaia' if r['band']=='GaiaG' else 'ZTF'))
c=list(csv.DictReader(open(D+'catalina_csdr2.csv'))); med=np.median([float(x['Mag']) for x in c])
for x in c: pts.append((float(x['MJD']),float(x['Mag'])-med,'Catalina'))
out=[]
for s in ('Catalina','Gaia','ZTF'):
    a=np.array([(t,d) for t,d,ss in pts if ss==s]); n=np.round(a[:,0])
    for u in np.unique(n): out.append((a[n==u,0].mean(),np.median(a[n==u,1]),s))
out.sort(); t=np.array([o[0] for o in out]); dm=np.array([o[1] for o in out]); sv=np.array([o[2] for o in out])
L=np.clip(1-10**(-0.4*dm),0,1)          # fraction of light lost
dim=dm>=0.3
print('nights',len(t),'dimmed',dim.sum(),'span %.1f yr'%((t.max()-t.min())/365.25))
HWF=22.0/109.15                         # window half-width as fraction of period (kept from the charts)
def contrast(tt,LL,P,C):
    off=(((tt-C)/P+0.5)%1-0.5); w=np.abs(off)<=HWF
    if w.sum()<5 or (~w).sum()<5: return -1
    return LL[w].mean()-LL[~w].mean()   # mean light lost inside minus outside the window
def scan(tt,LL,Ps,nc=120):
    best=(-1,None,None)
    S=np.zeros(len(Ps)); Cb=np.zeros(len(Ps))
    for i,P in enumerate(Ps):
        cs=60000+np.linspace(-P/2,P/2,nc,endpoint=False)
        v=[contrast(tt,LL,P,cc) for cc in cs]; j=int(np.argmax(v)); S[i]=v[j]; Cb[i]=cs[j]
    return S,Cb
Ps=np.arange(106.0,112.0,0.01)
S,Cb=scan(t,L,Ps); i=int(np.argmax(S)); Pbest,Cbest=Ps[i],Cb[i]
print('ALL: best P %.2f d, window centre MJD %.1f (+N*P), contrast %.3f'%(Pbest,Cbest,S[i]))
# bootstrap over cycles for P uncertainty
cyc=np.round((t-Cbest)/Pbest).astype(int); uc=np.unique(cyc); rng=np.random.default_rng(7); Pb=[]
for b in range(150):
    pick=rng.choice(uc,len(uc),replace=True); idx=np.concatenate([np.where(cyc==k)[0] for k in pick])
    s,_=scan(t[idx],L[idx],np.arange(Pbest-1.2,Pbest+1.2,0.02),nc=60); Pb.append(np.arange(Pbest-1.2,Pbest+1.2,0.02)[int(np.argmax(s))])
Pb=np.array(Pb); print('bootstrap over cycles: P = %.2f, 68%% range %.2f-%.2f, 95%% range %.2f-%.2f'%(np.median(Pb),*np.percentile(Pb,[16,84]),*np.percentile(Pb,[2.5,97.5])))
# ---- epoch splits: best P on each, and best centre at the global P
eps=[('2005-2010',53000,55562),('2011-2016',55562,57754),('2017-2025',57754,61000)]
ep_res={}
for nm,a,b in eps:
    m=(t>=a)&(t<b); s,cb=scan(t[m],L[m],Ps,nc=80); j=int(np.argmax(s))
    cs=Cbest+np.linspace(-Pbest/2,Pbest/2,220,endpoint=False); v=[contrast(t[m],L[m],Pbest,cc) for cc in cs]; k=int(np.argmax(v))
    # bootstrap the centre at fixed global P
    cy=np.round((t[m]-Cbest)/Pbest).astype(int); u=np.unique(cy); cb_=[]
    tm,Lm=t[m],L[m]
    for bb in range(150):
        pick=rng.choice(u,len(u)); idx=np.concatenate([np.where(cy==q)[0] for q in pick]); vv=[contrast(tm[idx],Lm[idx],Pbest,cc) for cc in cs[::2]]; cb_.append(cs[::2][int(np.argmax(vv))])
    shift=((np.array(cb_)-Cbest+Pbest/2)%Pbest)-Pbest/2
    ep_res[nm]=dict(nights=int(m.sum()),own_best_P=round(float(Ps[j]),2),centre_shift_days=round(float(((cs[k]-Cbest+Pbest/2)%Pbest)-Pbest/2),1),shift_68=[round(float(x),1) for x in np.percentile(shift,[16,84])])
    print('%s: nights %d | its own best P %.2f | window centre vs global ephemeris: %+.1f d (68%%: %+.1f to %+.1f)'%(nm,m.sum(),Ps[j],ep_res[nm]['centre_shift_days'],*ep_res[nm]['shift_68']))
# ---- per-cycle timing (O-C) on the global ephemeris
off=(((t-Cbest)/Pbest+0.5)%1-0.5)*Pbest; cyc=np.round((t-Cbest)/Pbest).astype(int)
oc=[]
for k in np.unique(cyc):
    m=(cyc==k)&dim&(np.abs(off)<=40)
    if m.sum()>=2:
        w=L[m]; oc.append((k,Cbest+k*Pbest,np.sum(off[m]*w)/w.sum(),m.sum(),off[(cyc==k)].min(),off[(cyc==k)].max()))
oc=np.array(oc); print('cycles timed (>=2 dimmed nights):',len(oc))
k_,t_,o_=oc[:,0],oc[:,1],oc[:,2]
for deg in (0,1,2):
    cf=np.polyfit(k_,o_,deg) if deg>0 else np.array([o_.mean()]); r=o_-np.polyval(cf,k_)
    print(' O-C fit degree %d: residual scatter %.1f d; coeffs %s'%(deg,r.std(ddof=deg+1),np.round(cf,4)))
cf1=np.polyfit(k_,o_,1,cov=True); print(' linear slope = period correction %.3f +- %.3f d per cycle'%(cf1[0][0],np.sqrt(cf1[1][0,0])))
cf2=np.polyfit(k_,o_,2,cov=True); print(' quadratic term %.5f +- %.5f d/cycle^2 (period change %.4f +- %.4f d per cycle)'%(cf2[0][0],np.sqrt(cf2[1][0,0]),2*cf2[0][0],2*np.sqrt(cf2[1][0,0])))
# null for O-C scatter: what scatter would random placement inside a +-22 d window give? (uniform: 22/sqrt3=12.7 d)
print(' scatter if fades fell uniformly at random inside the +-22 d window: %.1f d'%(22/np.sqrt(3)))
# ---- average fade shape (fold on best ephemeris)
edges=np.arange(-Pbest/2,Pbest/2+0.01,Pbest/22); cen=(edges[:-1]+edges[1:])/2
def wilson(k,n,z=1.96):
    if n==0: return (np.nan,np.nan)
    p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d; h=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n))/d; return (c-h,c+h)
shape=[]
for a,b,cc in zip(edges[:-1],edges[1:],cen):
    m=(off>=a)&(off<b); n=m.sum(); k=dim[m].sum(); lo,hi=wilson(k,n)
    shape.append(dict(centre_d=round(float(cc),1),nights=int(n),dimmed=int(k),frac=round(k/n,3) if n else None,frac95=[round(lo,3),round(hi,3)],median_loss=round(float(np.median(L[m])),3) if n else None,p90_loss=round(float(np.percentile(L[m],90)),3) if n else None))
    print(' %+6.1f d  n %3d  dimmed %2d (%3.0f%%, 95%% %3.0f-%3.0f)  median loss %4.0f%%  deep (90th pct) loss %4.0f%%'%(cc,n,k,100*k/max(n,1),100*lo,100*hi,100*np.median(L[m]),100*np.percentile(L[m],90)))
# asymmetry: light lost in first half vs second half of the window, bootstrap over cycles
def asym(idx):
    o=off[idx]; l=L[idx]; f=(o>=-22)&(o<0); s=(o>=0)&(o<=22)
    return l[s].mean()-l[f].mean(), np.sum(o[(np.abs(o)<=22)]*l[(np.abs(o)<=22)])/max(l[(np.abs(o)<=22)].sum(),1e-9)
A0=asym(np.arange(len(t))); uc=np.unique(cyc); bs=[]
for b in range(2000):
    pick=rng.choice(uc,len(uc)); idx=np.concatenate([np.where(cyc==q)[0] for q in pick]); bs.append(asym(idx))
bs=np.array(bs)
print('asymmetry: mean loss second half minus first half = %+.3f (95%% %+.3f to %+.3f); loss-weighted centre of the fade %+.1f d (95%% %+.1f to %+.1f)'%(A0[0],*np.percentile(bs[:,0],[2.5,97.5]),A0[1],*np.percentile(bs[:,1],[2.5,97.5])))
# ---- updated windows
def iso(m): return (dt.datetime(1858,11,17)+dt.timedelta(days=float(m))).strftime('%d %b %Y')
now=(dt.datetime(2026,12,10)-dt.datetime(1858,11,17)).days; k0=int(np.ceil((now-Cbest)/Pbest-0.5))
wins=[]
for k in range(k0,k0+4):
    cc=Cbest+k*Pbest; wins.append((iso(cc-22),iso(cc+22),iso(cc)))
    print('window: %s to %s (centre %s)'%wins[-1])
json.dump(dict(P_best=round(float(Pbest),3),centre_mjd=round(float(Cbest),2),P_boot_68=[round(float(x),2) for x in np.percentile(Pb,[16,84])],P_boot_95=[round(float(x),2) for x in np.percentile(Pb,[2.5,97.5])],epochs=ep_res,oc=[dict(cycle=int(a),centre_mjd=round(float(b),1),offset_d=round(float(cdx),1),n_dimmed=int(n)) for a,b,cdx,n,_,__ in oc],shape=shape,asym_second_minus_first=round(float(A0[0]),3),asym95=[round(float(x),3) for x in np.percentile(bs[:,0],[2.5,97.5])],windows=wins),open(D+'clock_shape.json','w'),indent=1)
np.savez('/tmp/clock_shape.npz',t=t,L=L,dim=dim,off=off,cyc=cyc,oc=oc,Ps=Ps,S=S,Pbest=Pbest,Cbest=Cbest,cen=cen)
