"""Aperture-size test: how much light (e-/s) goes missing in-transit inside circles of growing radius
centred on the target, and inside a small circle centred on a named neighbour.
On-target dip: almost all the missing light is already inside ~1.5 px. Off-target dip N px away: the missing
light appears only when the circle reaches the neighbour, and is largest in a circle centred on it.
Control: the same measurement half a period later (or 2 d later for single events) must give ~0."""
import sys, json, numpy as np; sys.path.insert(0,'/mnt/project-files/shared-data')
import lccache as lc
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter
RADII=[1.0,1.5,2.5,3.5,4.5]
_CACHE={}
BIN_S=1800.0   # seconds; set to 600 for transits shorter than ~2.5 h

def intr(t,eph,frac):
    if eph['kind']=='single': return np.abs(t-eph['tc'])<frac*eph['dur']
    x=(((t-eph['t0'])/eph['P']+0.5)%1-0.5)*eph['P']; return np.abs(x)<frac*eph['dur']

def apflux(fl,x0,y0,r):
    yy,xx=np.mgrid[:fl.shape[1],:fl.shape[2]]
    # soft-edged circle (sub-pixel sampling) so small radii are well defined
    n=5; w=np.zeros(fl.shape[1:])
    for dy in (np.arange(n)+0.5)/n-0.5:
        for dx in (np.arange(n)+0.5)/n-0.5:
            w+=((xx+dx-x0)**2+(yy+dy-y0)**2<=r*r)
    w/=n*n
    return (fl*w[None]).sum(axis=(1,2)), w.sum()

def measure(t,f,eph,win_d):
    """missing flux (out - in) in e/s and its error, summed evidence over events in this sector."""
    cad=np.median(np.diff(t)); k=int(win_d/cad)|1
    m_in=intr(t,eph,0.75); core=intr(t,eph,0.35)
    if core.sum()<3: return None
    ff=f.copy(); ff[m_in]=np.nan
    # running median baseline over out-of-transit points (interpolate across the transit)
    idx=np.arange(len(t)); good=np.isfinite(ff)
    base=np.interp(idx,idx[good],median_filter(ff[good],size=k,mode='nearest'))
    res=f-base
    near=intr(t,eph,3.0)&~m_in
    if near.sum()<10: return None
    sig=1.4826*np.median(np.abs(res[near]-np.median(res[near])))
    d=np.median(res[near])-np.mean(res[core]); e=sig/np.sqrt(core.sum())*1.3
    return d,e,int(core.sum())

def run(tic,eph,nbrs=(),sectors=None,size=15,inject=None):
    g=lc.gaia_for_tic(tic); cuts=lc.tesscut(tic,sectors=sectors,size=size)
    out={'tic':tic,'eph':eph,'radii_px':RADII,'sectors':{}}
    ctl=dict(eph)
    if eph['kind']=='single': ctl['tc']=eph['tc']+2.0
    else: ctl['t0']=eph['t0']+0.5*eph['P']
    win=max(0.75,4*eph['dur'])
    for s,path in sorted(cuts.items()):
        if path not in _CACHE:
            with fits.open(path) as h:
                d=h[1].data; w=WCS(h[2].header); t=np.asarray(d['TIME'],float); fl=np.asarray(d['FLUX'],float); q=np.asarray(d['QUALITY'])
            ok=(q==0)&np.isfinite(t)&np.all(np.isfinite(fl),axis=(1,2)); t,fl=t[ok],fl[ok]
            cad=np.median(np.diff(t))*86400 if len(t)>10 else BIN_S
            if cad<0.8*BIN_S:      # bin fast-cadence sectors (200 s, 600 s) to BIN_S: same science, far fewer points
                gi=np.floor((t-t[0])*86400/BIN_S).astype(int); u,inv,cnt=np.unique(gi,return_inverse=True,return_counts=True)
                tb=np.zeros(len(u)); fb=np.zeros((len(u),)+fl.shape[1:]); np.add.at(tb,inv,t); np.add.at(fb,inv,fl)
                full=cnt>=0.6*cnt.max(); t,fl=(tb/cnt)[full],(fb/cnt[:,None,None])[full]
            _CACHE[path]=(w,t,fl)
        w,t,fl=_CACHE[path]
        if len(t)<100 or not intr(t,eph,0.35).sum()>=3: continue
        # background per cadence: median of the faintest 25% of pixels (by time-median brightness)
        med=np.median(fl,axis=0); faint=med<=np.percentile(med,25)
        bkg=np.median(fl[:,faint],axis=1); fl=fl-bkg[:,None,None]
        yr=2000+(np.median(t)+2457000-2451544.5)/365.25; dt=yr-2016.0
        def pix(ra,dec,pmra,pmdec):
            pmra=0 if pmra is None or pmra!=pmra else pmra; pmdec=0 if pmdec is None or pmdec!=pmdec else pmdec
            return [float(v) for v in w.world_to_pixel_values(ra+pmra*dt/3.6e6/np.cos(np.radians(dec)),dec+pmdec*dt/3.6e6)]
        x0,y0=pix(g['ra'],g['dec'],g.get('pmra'),g.get('pmdec'))
        # recentre on the flux-weighted centroid within 1.5 px (cancels WCS offsets)
        yy,xx=np.mgrid[:med.shape[0],:med.shape[1]]; mm=np.median(fl,axis=0); sel=(xx-x0)**2+(yy-y0)**2<=1.6**2
        wgt=np.clip(mm[sel],0,None); cx,cy=(xx[sel]*wgt).sum()/wgt.sum(),(yy[sel]*wgt).sum()/wgt.sum(); dx,dy=cx-x0,cy-y0
        if not np.isfinite(wgt.sum()) or wgt.sum()<=0 or np.median(apflux(fl,x0+dx,y0+dy,2.5)[0])<50:
            out.setdefault('empty_sectors',[]).append(int(s)); continue   # blank cutout: unmeasured, never a pass
        if inject is not None:
            dep,off=inject; off=float(off); G=np.exp(-((xx-(x0+dx+off))**2+(yy-(y0+dy))**2)/(2*0.85**2)); G/=G.sum()
            fl=fl.copy(); fl[intr(t,ctl,0.5)]-=dep*G[None]
        rec={'n':len(t),'shift':[dx,dy],'target':{},'control':{},'nbr':{},'nbr_control':{},'bkg_dip':None}
        for e,key in ((eph,'target'),(ctl,'control')):
            for r in RADII:
                f,_=apflux(fl,x0+dx,y0+dy,r); m=measure(t,f,e,win)
                if m: rec[key][str(r)]=m
        m=measure(t,bkg,eph,win); rec['bkg_dip']=m
        rec['flux_r']= {str(r):float(np.median(apflux(fl,x0+dx,y0+dy,r)[0])) for r in RADII}
        for nb in nbrs:
            nx,ny=pix(nb['ra'],nb['dec'],nb.get('pmra'),nb.get('pmdec')); nx+=dx; ny+=dy
            if not (1<nx<size-2 and 1<ny<size-2): continue
            f,_=apflux(fl,nx,ny,1.5)
            for e,key in ((eph,'nbr'),(ctl,'nbr_control')):
                m=measure(t,f,e,win)
                if m: rec[key][nb['name']]=m+(float(np.hypot(nx-x0-dx,ny-y0-dy)),)
        out['sectors'][int(s)]=rec
    # combine (inverse-variance) over sectors
    def comb(key,sub):
        v=[(r[key][sub][0],r[key][sub][1]) for r in out['sectors'].values() if sub in r[key] and np.isfinite(r[key][sub][1]) and r[key][sub][1]>0]
        if not v: return None
        v=np.array(v)
        # robust: drop sectors more than 6 robust sigma from the sector median (one bad sector, e.g. the
        # Sector 4 instrument anomaly, otherwise swamps the weighted mean), then weight by 1/error^2
        if len(v)>=5:
            med=np.median(v[:,0]); mad=1.4826*np.median(np.abs(v[:,0]-med)); keep=np.abs(v[:,0]-med)<=6*max(mad,np.median(v[:,1]))
            v=v[keep]
        wt=1/v[:,1]**2; return float((v[:,0]*wt).sum()/wt.sum()), float(1/np.sqrt(wt.sum())), len(v)
    out['combined']={k:{str(r):comb(k,str(r)) for r in RADII} for k in ('target','control')}
    out['combined']['nbr']={nb['name']:comb('nbr',nb['name']) for nb in nbrs}
    out['combined']['nbr_control']={nb['name']:comb('nbr_control',nb['name']) for nb in nbrs}
    return out

def gaia_nb(tic,ids,radius=120):
    c=lc.gaia_cone(tic,radius_arcsec=radius); o=[]
    for i,name in ids:
        r=c[c.source_id.astype('int64')==int(i)].iloc[0]
        o.append(dict(name=name,ra=float(r.ra),dec=float(r.dec),pmra=r.pmra,pmdec=r.pmdec,G=float(r.phot_g_mean_mag),sep=float(r.sep_arcsec)))
    return o

if __name__=='__main__':
    which=sys.argv[1]
    if which=='7552':
        tic=235057120; eph=dict(kind='periodic',P=13.174281238060736,t0=3699.28528,dur=3.066/24)
        nb=gaia_nb(tic,[(4768586125849189760,'G15.9@60'),(4768586160208927872,'G12.9@44'),(4768586155913611008,'G18.9@43')])
    elif which=='7766':
        tic=384482338; eph=dict(kind='periodic',P=3.672716136771796,t0=3772.107988,dur=5.40/24); 
        c=lc.gaia_cone(tic,radius_arcsec=60); c=c[(c.sep_arcsec>3)&(c.phot_g_mean_mag<16.5)].sort_values('phot_g_mean_mag').head(6)
        nb=[dict(name='G%.1f@%.0f'%(r.phot_g_mean_mag,r.sep_arcsec),ra=float(r.ra),dec=float(r.dec),pmra=r.pmra,pmdec=r.pmdec) for r in c.itertuples()]
    elif which=='4027':
        tic=402710280; eph=dict(kind='periodic',P=36.33986,t0=3838.2008,dur=5.27/24)
        c=lc.gaia_cone(tic,radius_arcsec=60); c=c[(c.sep_arcsec>15)&(c.phot_g_mean_mag<16.5)].sort_values('phot_g_mean_mag').head(5)
        nb=[dict(name='G%.1f@%.0f'%(r.phot_g_mean_mag,r.sep_arcsec),ra=float(r.ra),dec=float(r.dec),pmra=r.pmra,pmdec=r.pmdec) for r in c.itertuples()]
    elif which=='1939':
        tic=193980106; eph=dict(kind='single',tc=3575.8466,dur=8.8/24)
        c=lc.gaia_cone(tic,radius_arcsec=60); c=c[(c.sep_arcsec>15)&(c.phot_g_mean_mag<16.0)].sort_values('phot_g_mean_mag').head(5)
        nb=[dict(name='G%.1f@%.0f'%(r.phot_g_mean_mag,r.sep_arcsec),ra=float(r.ra),dec=float(r.dec),pmra=r.pmra,pmdec=r.pmdec) for r in c.itertuples()]
    o=run(tic,eph,nb)
    tot=o['combined']['target']['3.5'][0]; o['injected']={}
    c0=o['combined']['control']
    for off in (0,0.67,1,2,3):
        oi=run(tic,eph,nb,inject=(tot,off)); c=oi['combined']['control']
        # differential: planted run minus the same windows without the plant (removes systematics in the control windows)
        o['injected'][str(off)]={r:(c[r][0]-c0[r][0],c[r][1],c[r][2]) for r in c}
        o.setdefault('injected_nbr',{})[str(off)]={k:(v[0]-o['combined']['nbr_control'][k][0],v[1]) for k,v in oi['combined']['nbr_control'].items() if v}
    def C(c):
        a,b=c['1.0'],c['2.5']; return (a[0]/b[0], abs(a[0]/b[0])*np.hypot(a[1]/a[0],b[1]/b[0]))
    o['concentration']={'real':C(o['combined']['target']),**{'inj_off%s'%k:C(v) for k,v in o['injected'].items()}}
    print('empty sectors (unmeasured):',o.get('empty_sectors'))
    print('concentration dF(r=1)/dF(r=2.5):',{k:'%.2f+-%.2f'%v for k,v in o['concentration'].items()})
    json.dump(o,open(f'apdepth_{tic}.json','w'),indent=1,default=float)
    print('TIC',tic,'sectors used',list(o['sectors']))
    for k in ('target','control'):
        print(k,{r:(None if v is None else '%.2f+-%.2f (n%d)'%v) for r,v in o['combined'][k].items()})
    print('nbr',{r:(None if v is None else '%.2f+-%.2f (n%d)'%v) for r,v in o['combined']['nbr'].items()})
    print('nbr_control',{r:(None if v is None else '%.2f+-%.2f (n%d)'%v) for r,v in o['combined']['nbr_control'].items()})
    print('median flux in r:',{r:round(np.median([s['flux_r'][r] for s in o['sectors'].values()]),0) for r in map(str,RADII)})
    print('bkg dip per sector (e/s per px):',{s:(None if r['bkg_dip'] is None else round(r['bkg_dip'][0]/max(r['bkg_dip'][1],1e-9),1)) for s,r in o['sectors'].items()})
