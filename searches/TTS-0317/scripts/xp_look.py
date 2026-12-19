"""First look at Gaia DR4 epoch BP/RP spectra of Veil (uncalibrated, pseudo-wavelength).
Input xp_epoch.parquet from Golden_sample/XpEpochSpectrumGoldenSample (ESA bulk files)."""
import pyarrow.parquet as pq, numpy as np, json
t=pq.read_table('xp_epoch.parquet').to_pandas().sort_values('bp_obs_time').reset_index(drop=True)
def grid(col,g):
    out=[]
    for _,r in t.iterrows():
        pw=np.array(r[col+'_pseudo_wavelength']); f=np.array(r[col+'_flux']); o=np.argsort(pw)
        out.append(np.interp(g,pw[o],f[o],left=np.nan,right=np.nan))
    return np.array(out)
gb=np.arange(14,46,1.0); gr=np.arange(10,50,1.0)
B=grid('bp',gb); Rr=grid('rp',gr)
tb=np.nansum(B,axis=1); tr=np.nansum(Rr,axis=1)
mjd=t.bp_obs_time.values+55197.0   # days from JD 2455197.5 -> MJD
# normal level: median of the brightest 40% after dropping wild outliers
ok=(tr<3*np.nanmedian(tr))&(tb<3*np.nanmedian(tb))&(tr>0)&(tb>0)
print('transits',len(t),'usable',ok.sum(),'outliers',(~ok).sum(), 'outlier mjd',np.round(mjd[~ok],1))
normR=np.median(np.sort(tr[ok])[-int(0.4*ok.sum()):]); normB=np.median(np.sort(tb[ok])[-int(0.4*ok.sum()):])
dR=-2.5*np.log10(tr/normR); dB=-2.5*np.log10(tb/normB)
ref=ok&(abs(dR)<0.08)&(abs(dB)<0.08)
refB=np.nanmedian(B[ref],axis=0); refR=np.nanmedian(Rr[ref],axis=0)
dim=ok&(dR>=0.25)
print('reference transits',ref.sum(),'dimmed transits (RP >=0.25 mag)',dim.sum())
for i in np.where(dim)[0]: print(f'  MJD {mjd[i]:.2f}  A_BP {dB[i]:.2f}  A_RP {dR[i]:.2f}  ratio {dB[i]/dR[i]:.2f}')
lam_b=lambda pw: 680-(pw-14)/(46-14)*(680-350)   # rough, linear: red edge at low pseudo-wavelength
lam_r=lambda pw: 640+(pw-10)/(50-10)*(1050-640)
def binned(A,g,edges):
    return [np.nanmedian(A[:,(g>=a)&(g<b)],axis=1) for a,b in zip(edges[:-1],edges[1:])]
eb=np.array([14,18,22,26,30,34,40,46]); er=np.array([10,15,20,25,30,35,40,45,50])
AB=-2.5*np.log10(np.clip(B,1e-3,None)/refB); AR=-2.5*np.log10(np.clip(Rr,1e-3,None)/refR)
bb=np.array(binned(AB,gb,eb)).T; rr_=np.array(binned(AR,gr,er)).T
allA=np.hstack([bb[:, ::-1], rr_])   # blue -> red
lam=np.r_[[lam_b((a+b)/2) for a,b in zip(eb[:-1],eb[1:])][::-1],[lam_r((a+b)/2) for a,b in zip(er[:-1],er[1:])]]
norm=allA/np.nanmean(rr_[:,2:6],axis=1,keepdims=True)   # relative to mid-RP (~750-900 nm)
print('approx nm      ',' '.join(f'{x:6.0f}' for x in lam))
med=np.nanmedian(norm[dim],axis=0); lo=np.nanpercentile(norm[dim],16,axis=0); hi=np.nanpercentile(norm[dim],84,axis=0)
print('A/A(RP mid) med',' '.join(f'{x:6.2f}' for x in med))
print('           16% ',' '.join(f'{x:6.2f}' for x in lo))
print('           84% ',' '.join(f'{x:6.2f}' for x in hi))
deep=dim&(dR>=1.0); shal=dim&(dR<1.0)
for lab,m in (('deep (A_RP>=1)',deep),('shallow',shal)):
    if m.sum(): print(f'{lab:15s}',' '.join(f'{x:6.2f}' for x in np.nanmedian(norm[m],axis=0)),' n',m.sum())
# scatter of reference transits themselves (noise floor), in mag
print('ref scatter mag',' '.join(f'{x:6.3f}' for x in np.nanstd(allA[ref],axis=0)))
json.dump({'approx_nm':lam.round(0).tolist(),'ratio_median':med.round(3).tolist(),'ratio_16':lo.round(3).tolist(),'ratio_84':hi.round(3).tolist(),'n_dimmed':int(dim.sum()),'n_ref':int(ref.sum()),
 'dimmed':[{'mjd':round(float(mjd[i]),2),'A_BP':round(float(dB[i]),3),'A_RP':round(float(dR[i]),3),'curve':[None if not np.isfinite(v) else round(float(v),3) for v in norm[i]]} for i in np.where(dim)[0]]},open('xp_look.json','w'),indent=1)
