# Per-event triage metrics and gates for single-transit candidates. Fail-closed: missing / NaN /
# empty inputs FAIL. All metrics computed on sign*flux so the inverted null run sees the same gates.
import numpy as np
BAD_BITS=1|2|4|8|32|128   # attitude tweak, safe mode, coarse point, earth point, desat, manual exclude
def _rz(x):
    x=x[np.isfinite(x)]
    if len(x)<10: return np.nan
    return 1.4826*np.median(np.abs(x-np.median(x)))
def metrics(L,tc,dur_h,sign=1):
    D=dur_h/24.; s=None
    m0=np.abs(L['t']-tc)<0.5*D
    if m0.sum()==0: return {'ok':False}
    s=np.bincount(L['s'][m0]).argmax(); S=L['s']==s
    gg=S&(L['q']==0)&np.isfinite(L['f']); best=-1e9; tc0=tc
    for dt in np.arange(-D/3,D/3+1e-9,10/1440.):
        w_=gg&(np.abs(L['t']-tc0-dt)<0.5*D)
        if w_.sum()>3:
            v=np.mean(sign*(1-L['f'][w_]))
            if v>best: best=v; tc=tc0+dt
    t=L['t'][S]; f=L['f'][S].astype(float); q=L['q'][S]; b=L['b'][S].astype(float); c1=L['c1'][S].astype(float); c2=L['c2'][S].astype(float)
    good=(q==0)&np.isfinite(f)
    # local linear baseline from 1.5 D on each side (excluding event)
    win=np.abs(t-tc)<0.5*D; side=(np.abs(t-tc)>=0.5*D+0.02)&(np.abs(t-tc)<2.0*D+0.02)
    L_=side&(t<tc)&good; R_=side&(t>tc)&good
    r={'tc':tc,'sector':int(s),'cam':int(L['cam'][S][0]),'ccd':int(L['ccd'][S][0])}
    cad=np.median(np.diff(t[good])) if good.sum()>10 else np.nan
    r['cov_in']=(win&good).sum()*cad/D; r['cov_L']=L_.sum()*cad/(1.5*D); r['cov_R']=R_.sum()*cad/(1.5*D)
    # distance to nearest gap (>0.5 d) or sector edge
    tg=t[good]; gaps=np.where(np.diff(tg)>0.5)[0]
    edges=np.concatenate([[tg[0]],tg[gaps],tg[gaps+1],[tg[-1]]]) if len(tg) else np.array([np.nan])
    r['edge_d']=np.min(np.abs(edges-tc))
    wq=np.abs(t-tc)<0.5*D+0.1
    r['n_badflag']=int(((q[wq]&BAD_BITS)>0).sum()); r['frac_flag']=float((q[wq]!=0).mean()) if wq.sum() else np.nan
    def dz(x):
        g=np.isfinite(x)&good
        if (win&g).sum()<3 or (side&g).sum()<6: return np.nan
        # baseline: linear fit to sides
        A=np.polyfit(t[side&g]-tc,x[side&g],1); d=np.mean(x[win&g]-np.polyval(A,t[win&g]-tc))
        # noise of a D-long average from the sector's own scatter (red noise included via binning)
        tt=t[g]; xx=x[g]; k=np.floor((tt-tt[0])/D).astype(int); _,inv,cnt=np.unique(k,return_inverse=True,return_counts=True)
        mb=np.bincount(inv,xx)/cnt; mb=mb[cnt>=max(3,0.5*np.median(cnt))]
        sig=_rz(np.diff(mb))/np.sqrt(2)
        return d/sig if sig>0 else np.nan
    y=sign*(1-f)   # dip positive
    r['dep_z']=dz(y)
    r['bkg_z']=dz(b); r['cen_z']=np.hypot(dz(c1),dz(c2))
    # symmetry: first vs second half depth
    g=good&win; h1=g&(t<tc); h2=g&(t>=tc); sd=_rz(y[good&side]) if (good&side).sum()>10 else np.nan
    if h1.sum()>=2 and h2.sum()>=2 and sd==sd:
        base=np.median(y[good&side]); r['depth']=np.mean(y[g])-base
        a=abs(np.mean(y[h1])-np.mean(y[h2]))
        # asymmetric only if significant (>3 sig) AND large (>30% of the depth): a slightly off-centre box
        # on a deep, clean transit is not asymmetric
        r['asym_z']=a/(sd*np.sqrt(1/h1.sum()+1/h2.sum())) if a>0.3*abs(r['depth']) else 0.0
    else: r['asym_z']=np.nan; r['depth']=np.nan
    # flare / jump / asteroid check: any 30-min bin within 1 d (outside the event) more than 4 sigma on the
    # OPPOSITE side of the dip (a bump next to a dip = flare, jump, or asteroid crossing aperture + background)
    near=good&(np.abs(t-tc)<1.0)&~win
    if sd==sd and near.sum()>10:
        base_=np.median(y[good&side]); tb_=np.floor((t[near]-tc)/(30/1440.)).astype(int)
        _,iv,cn=np.unique(tb_,return_inverse=True,return_counts=True); mb_=np.bincount(iv,y[near])/cn
        sb=sd/np.sqrt(np.maximum(cn,1)); zz=((base_-mb_)/sb)[cn>=2]; r['bump_max']=float(zz.max()) if len(zz) else np.nan
        # one 4-sigma bin among ~90 happens by chance; two, or one above 6 sigma, does not
        r['flare_n']=int((zz>4).sum()>=2 or (zz>6).any())
    else: r['flare_n']=-1
    # quiet-star check: scatter of D-long averages of the (2-d median) detrended sector light curve,
    # relative to what white noise alone would give. Spotted / pulsating stars make fake dips.
    from scipy.ndimage import median_filter
    if good.sum()>200:
        tg_=t[good]; fg_=f[good]; n_=int(2.0/cad)|1; tr=median_filter(fg_,n_,mode='nearest'); x=fg_/tr
        k=np.floor((tg_-tg_[0])/D).astype(int); _,inv,cnt=np.unique(k,return_inverse=True,return_counts=True)
        mb=np.bincount(inv,x)/cnt; ok=cnt>=0.7*np.median(cnt)
        white=_rz(np.diff(x))/np.sqrt(2)/np.sqrt(np.median(cnt))
        r['var_ratio']=_rz(mb[ok])/white if white>0 else np.nan
    else: r['var_ratio']=np.nan
    r['ok']=True
    return r
def p_min(dur_h,rho_sun):
    """Shortest period (central transit, circular) giving this duration: T0 = 13 h (P/365 d)^(1/3) rho^(-1/3)."""
    return 365.25*(dur_h/13.0)**3*rho_sun
def evaluate(r,ev,star,cm_p,known):
    """r: metrics, ev: (t,dur,depth,ses,sector), star: dict(rad,mass), cm_p: Poisson probability of seeing at least
    this many other stars (same sector+camera) with an SES>7 event (either sign) within +-0.2 d, given the
    sector-camera's mean event rate, known: dict(toi:bool, tce_epoch:bool)."""
    n=lambda k: float(r.get(k,np.nan)) if r.get(k) is not None else np.nan
    Rs=float(star.get('rad',np.nan)); Ms=float(star.get('mass',np.nan))
    dep=n('depth'); Rp=np.sqrt(dep)*Rs*109.1 if dep>0 else np.nan
    rho=Ms/Rs**3 if Rs>0 else np.nan; pmin=p_min(ev[1],rho)
    G=[('K0 not TOI/CTOI host',not known.get('toi',True)),
       ('K1 no SPOC TCE transit at this time',not known.get('tce_epoch',True)),
       ('C0 metrics computed',bool(r.get('ok'))),
       ('C1 common-mode: not a crowded time on this camera (p>=0.01)',cm_p==cm_p and cm_p>=0.01),
       ('C2 data inside (>=70%) and both sides (>=60%)',n('cov_in')>=0.7 and n('cov_L')>=0.6 and n('cov_R')>=0.6),
       ('C3 >=0.5 d from gaps/sector edges',n('edge_d')>=0.5),
       ('C4 no pointing/desat flags in window',r.get('n_badflag',1)==0),
       ('C5 background flat |z|<4',abs(n('bkg_z'))<4),
       ('C6 centroid shift z<5',n('cen_z')<5),
       ('C7 symmetric (halves <3 sig)',n('asym_z')<3),
       ('C8 no bump (2 bins >4 sig or 1 >6 sig) within 1 d',r.get('flare_n',-1)==0),
       ('C10 quiet star (D-binned scatter < 2.5x white)',n('var_ratio')<2.5),
       ('C9 local depth re-measured >=5 sig',n('dep_z')>=5),
       ('P1 Rp < 24 Re (not stellar)',Rp<24),
       ('P2 duration fits star (Pmin < 3000 d)',pmin<3000)]
    fail=next((g for g,ok in G if not ok),'PASS')
    return fail,dict(Rp=Rp,pmin=pmin,rho=rho)
