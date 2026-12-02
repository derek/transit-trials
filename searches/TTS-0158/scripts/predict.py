import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'/mnt/project-files/discovery-gaia-dr4/scripts')
import wobble_gates as W, wobble_transits as WT, lccache as lc
SID=5324213984677157760; TIC=401789773
orb=pd.read_csv('edge_on_short2.csv'); orb=orb[orb.source_id==SID]
side={}
for t in ['all_source_photometry','all_source_astrometry','ap_xp','all_source_rvs']:
    s=pd.read_csv(f'side2_{t}.csv'); s=s[s.source_id==SID].drop(columns=[c for c in ['ra','dec'] if c in s.columns]); side.update(s.iloc[0].to_dict())
def lcdata():
    out={}
    d=lc.lightcurve(TIC,'tess-spoc').good(); t=np.asarray(d['time']); f=np.asarray(d['pdcsap_flux']); sec=np.asarray(d['sector'])
    g=np.isfinite(t)&np.isfinite(f); out['tess-spoc']=(t[g],f[g]/np.nanmedian(f[g]),sec[g])
    d=lc.lightcurve(TIC,'qlp'); q=np.asarray(d['quality']); t=np.asarray(d['time']); sec=np.asarray(d['sector'])
    f=np.where(np.isfinite(np.asarray(d['det_flux'])),np.asarray(d['det_flux']),np.asarray(d['kspsap_flux']))
    g=np.isfinite(t)&np.isfinite(f)&(q==0); out['qlp']=(t[g],f[g],sec[g])
    return out
if __name__=='__main__':
    L=lcdata()
    for k,(t,f,s) in L.items(): print(k, len(t), sorted(set(s)), [ (int(x), round(t[s==x].min(),1), round(t[s==x].max(),1)) for x in sorted(set(s))])
    tall=np.sort(np.concatenate([L['tess-spoc'][0], L['qlp'][0][np.isin(L['qlp'][2],[89,90])]]))
    res={}
    for _,r in orb.iterrows():
        s=dict(r); s.update(side); s['MG']=s['phot_g_mean_mag']+5*np.log10(s['parallax']/100)
        if not np.isfinite(W._n(s.get('a_thiele_innes'))):
            import importlib; sys.path.insert(0,'dayone'); C=importlib.import_module('dr4_campbell')
        thr=dict(W.V_GP); thr['n_draws']=4000
        mp=W.mass_posterior(s,thr)
        tc=dict(WT.TC); tc['max_window_d']=1e9; tc['n_draws']=20000
        wt=WT.windows(s,mp,3800.0,tc=tc)
        print(r.solution_type,'m2',round(mp['med'],1),'[',round(mp['p16'],1),round(mp['p84'],1),'] inc',round(mp['inc_deg'],1),'R*',wt.get('R_star'))
        for c,v in wt['conj'].items():
            # fraction of conjunction-time posterior covered by TESS data (within +-T14/2)
            print(' conj',c,'P_geo',round(v['P_geo'],3),'n windows',len(v['windows']))
            for w in v['windows']:
                inwin=((tall>=w['btjd_lo'])&(tall<=w['btjd_hi'])).sum()
                if inwin: print('   cycle',w['cycle'],'window',round(w['btjd_lo'],1),round(w['btjd_hi'],1),'width',round(w['btjd_hi']-w['btjd_lo'],1),'T14 h',round(w['t14_h'],1),'TESS pts',inwin)
        res[r.solution_type]=dict(mass=mp,windows=wt)
    json.dump(res,open('pred_raw.json','w'),default=float,indent=1)
