import sys, csv, numpy as np
sys.path.insert(0,'/home/user/transit-trials/ops/gaia-dr4/scripts'); import bh_gb5 as G
csv.field_size_limit(10**9)
D='/mnt/project-files/dr4-explore/728670102601913728/'
def arr(s,typ=float):
    s=s.strip().strip('()')
    if s=='': return np.array([])
    if typ is bool: return np.array([x.strip()=='true' for x in s.split(',')])
    return np.array([float(x) if x.strip() not in('NaN','') else np.nan for x in s.split(',')])
rows=[];gm=[]
for r in csv.DictReader(open(D+'dl_EPOCH_ASTROMETRY.csv')):
    u=arr(r['used_by_agis_al'],bool); psi=arr(r['scan_pos_angle'])
    q=dict(used_by_agis_al=u,centroid_pos_al=arr(r['centroid_pos_al']),centroid_pos_error_al=arr(r['centroid_pos_error_al']),obs_time_tcb=arr(r['obs_time_tcb']),
           obs_time_bary_corr=float(r['obs_time_bary_corr'] or 0),scan_pos_angle=float(np.mean(psi[u]) if u.any() else np.mean(psi)),parallax_factor_al=float(r['parallax_factor_al'] or 'nan'),agis_source_excess_noise=0.0)
    if u.any() and np.isfinite(q['parallax_factor_al']): rows.append(q); gm.append(float(r['g_mag']) if r['g_mag'] else np.nan)
d=G.transits_from_epoch_astrometry(rows)
ph_=list(csv.DictReader(open(D+'dl_EPOCH_PHOTOMETRY.csv'))); pt=np.array([float(x['g_obs_time']) for x in ph_]); pg=np.array([float(x['g_mag']) for x in ph_])
gm=np.array([pg[np.argmin(abs(pt-t))] if np.min(abs(pt-t))<0.05 else np.nan for t in d['t']])
print('transits',len(d['t']),'t range',d['t'].min(),d['t'].max(),'median sig %.3f mas'%np.median(d['sig']),'w range',d['w'].min(),d['w'].max())
tref=float(np.mean(d['t']))
c0,b0=G.lin_fit(d,t_ref=tref); n=len(d['t'])
print('single-star fit: chi2 %.1f / dof %d ; offsets da %.3f dd %.3f mas, dpm %.3f %.3f mas/yr, dplx %.3f mas'%(c0,n-5,b0[0],b0[1],b0[2]*365.25,b0[3]*365.25,b0[4]))
res=d['w']-G.design(d,t_ref=tref)@b0
print('residual rms %.3f mas; scaled (res/sig) rms %.2f'%(res.std(),(res/d['sig']).std()))
# dimming vs residual
mjd=d['t']+55197.0
ph=(((mjd-60000)/109.15+0.5)%1-0.5)*109.15
dim=np.nan_to_num(gm,nan=0)>15.0
print('transit g_mag: n finite',np.isfinite(gm).sum(),'dimmed (G>15.0):',dim.sum())
print('|res|/sig median: dimmed %.2f, normal %.2f'%(np.median(np.abs(res/d['sig'])[dim]),np.median(np.abs(res/d['sig'])[~dim])))
# is there a coherent photocentre shift when dimmed? fit extra 2D offset for dimmed transits scaled by fractional dimming
frac=1-10**(-0.4*(np.nan_to_num(gm,nan=14.76)-14.76)); frac=np.clip(frac,0,1)
s,c=np.sin(d['psi']),np.cos(d['psi'])
M=np.c_[G.design(d,t_ref=tref), s*frac, c*frac]; wgt=1/d['sig']; beta,*_=np.linalg.lstsq(M*wgt[:,None],d['w']*wgt,rcond=None); r2=(d['w']-M@beta)*wgt
cov=np.linalg.inv((M*wgt[:,None]).T@(M*wgt[:,None])); scale=np.sqrt((r2@r2)/(n-7))
print('photocentre shift per 100%% dimming: dRA %.2f +- %.2f mas, dDec %.2f +- %.2f mas (errors scaled by sqrt(chi2/dof)=%.2f); dchi2 %.1f'%(beta[5],np.sqrt(cov[5,5])*scale,beta[6],np.sqrt(cov[6,6])*scale,scale,c0-r2@r2))
# circular orbit at fixed P: periodogram
Ps=np.exp(np.linspace(np.log(20),np.log(1500),3000)); dc=np.array([c0-G.lin_fit(d,P,0.0,0.0,tref)[0] for P in Ps])
k=np.argsort(dc)[::-1][:5]; print('circular-orbit periodogram top (P, dchi2):',[(round(Ps[i],1),round(dc[i],1)) for i in k])
c1,b1=G.lin_fit(d,109.15,0.0,0.0,tref); fM,a0=G.fM_from(b1[5],b1[6],b1[7],b1[8],1.29,109.15)
print('at P=109.15 d: dchi2 %.1f (4 extra params), photocentre semi-major axis a0 = %.3f mas'%(c0-c1,a0))
rng=np.random.default_rng(2); sh=[];a0s=[]
for j in range(500):
    d2=dict(d); d2['w']=G.design(d,t_ref=tref)@b0+rng.permutation(res)
    cc0,_=G.lin_fit(d2,t_ref=tref); cc1,bb=G.lin_fit(d2,109.15,0.0,0.0,tref); sh.append(cc0-cc1); a0s.append(G.fM_from(bb[5],bb[6],bb[7],bb[8],1.29,109.15)[1])
print('shuffle null at 109.15 d: dchi2 median %.1f 95%% %.1f ; a0 median %.3f 95%% %.3f 99%% %.3f mas'%(np.median(sh),np.percentile(sh,95),np.median(a0s),np.percentile(a0s,95),np.percentile(a0s,99)))
# injection: what a0 would we recover? inject circular orbit a0_inj random orientation
for a_inj in (0.1,0.15,0.2,0.3,0.5):
    det=0
    for j in range(200):
        inc=np.arccos(rng.uniform(-1,1)); Om=rng.uniform(0,2*np.pi); ph0=rng.uniform(0,2*np.pi)
        th=2*np.pi*(d['t']-tref)/109.15+ph0; x=a_inj*np.cos(th); y=a_inj*np.sin(th)*np.cos(inc)
        dra=x*np.sin(Om)+y*np.cos(Om); dde=x*np.cos(Om)-y*np.sin(Om)
        d2=dict(d); d2['w']=G.design(d,t_ref=tref)@b0+rng.permutation(res)+dra*s+dde*c
        cc0,_=G.lin_fit(d2,t_ref=tref); cc1,_=G.lin_fit(d2,109.15,0.0,0.0,tref); det+= (cc0-cc1)>np.percentile(sh,99)
    print('injected photocentre orbit %.2f mas: recovered above 99%% null in %d/200'%(a_inj,det))
