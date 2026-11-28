# Target's Gaia DR3 quality indicators vs similar stars (same G, colour, parallax range, within 7 deg).
import sys,os,json,io; sys.path.insert(0,'/mnt/project-files/shared-data')
import requests, pandas as pd, numpy as np, lccache as lc
U='https://gaia.ari.uni-heidelberg.de/tap/sync'
cols='source_id,phot_g_mean_mag,bp_rp,parallax,ruwe,astrometric_excess_noise_sig,ipd_frac_multi_peak,ipd_gof_harmonic_amplitude,phot_bp_rp_excess_factor,rv_amplitude_robust,rv_chisq_pvalue,rv_renormalised_gof,rv_nb_transits,radial_velocity_error,rv_method_used,non_single_star'
out={}
for tic in (402710280,4206066):
    g=lc.gaia_for_tic(tic); G=float(g['phot_g_mean_mag']); c=float(g['bp_rp']); p=float(g['parallax'])
    q=f"""select {cols} from gaiadr3.gaia_source where source_id={int(g['source_id'])}"""
    r=requests.post(U,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=300); r.raise_for_status(); T=pd.read_csv(io.StringIO(r.text)).iloc[0]
    q=f"""select top 20000 {cols} from gaiadr3.gaia_source where phot_g_mean_mag between {G-0.5} and {G+0.5} and bp_rp between {c-0.15} and {c+0.15}
    and parallax between {p*0.5} and {p*2} and 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{float(g['ra'])},{float(g['dec'])},15))"""
    r=requests.post(U,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=900); r.raise_for_status(); d=pd.read_csv(io.StringIO(r.text))
    d.to_csv(os.path.expanduser(f'~/work/out/gaia_peers_{tic}.csv'),index=False)
    o={'n_peers':len(d),'target':{k:(None if pd.isna(T[k]) else float(T[k])) for k in T.index if k!='source_id'}}
    for k in ['ruwe','astrometric_excess_noise_sig','ipd_frac_multi_peak','ipd_gof_harmonic_amplitude','phot_bp_rp_excess_factor','rv_amplitude_robust','rv_renormalised_gof','radial_velocity_error']:
        a=d[k].dropna().values; v=T[k]
        if pd.isna(v) or len(a)<20: o[k]=None; continue
        o[k]=dict(value=float(v),percentile=float(100*np.mean(a<v)),p97_7=float(np.percentile(a,97.7)),n=int(len(a)))
    out[str(tic)]=o; print(tic,json.dumps({k:v for k,v in o.items() if k!='target'},indent=0)); print(' target',o['target'])
json.dump(out,open(os.path.expanduser('~/work/out/gaia_peers.json'),'w'),indent=1)
