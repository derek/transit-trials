# Compare the target's Gaia DR3 quality indicators with ~similar stars (G 11.5-12.5, BP-RP 0.5-0.75,
# parallax 0.9-1.6 mas, within 7 deg of the target: same scanning pattern and similar crowding). Reports the target's percentile for RUWE, excess-noise significance,
# ipd_frac_multi_peak, ipd_gof_harmonic_amplitude and the RV-amplitude statistic.
import requests, pandas as pd, io, numpy as np, json
U='https://gaia.ari.uni-heidelberg.de/tap/sync'  # ESA archive down 2026-11-26 (DR4 prep page); ARI Heidelberg mirror of DR3
q="""select top 20000 source_id,phot_g_mean_mag,bp_rp,parallax,ruwe,astrometric_excess_noise_sig,ipd_frac_multi_peak,
ipd_gof_harmonic_amplitude,phot_bp_rp_excess_factor,rv_amplitude_robust,rv_chisq_pvalue,rv_renormalised_gof,rv_nb_transits,radial_velocity_error,non_single_star
from gaiadr3.gaia_source where phot_g_mean_mag between 11.5 and 12.5 and bp_rp between 0.5 and 0.75 and parallax between 0.9 and 1.6
and 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',105.076,-59.322,7))"""
r=requests.post(U,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=900)
r.raise_for_status(); d=pd.read_csv(io.StringIO(r.text)); d.to_csv('gaia_peers.csv',index=False)
T=dict(ruwe=1.7520206,astrometric_excess_noise_sig=64.791016,ipd_frac_multi_peak=1,ipd_gof_harmonic_amplitude=0.019043285,
       phot_bp_rp_excess_factor=1.1926801,rv_amplitude_robust=27.017946,radial_velocity_error=2.01983)
out={'n_peers':len(d)}
for k,v in T.items():
    a=d[k].dropna().values; out[k]=dict(target=v,percentile=float(100*np.mean(a<v)),p97_7=float(np.percentile(a,97.7)),median=float(np.median(a)),n=len(a))
rv=d[d.rv_nb_transits>=10]
out['rv_variable_KatzCriteria_frac_peers']=float(np.mean((rv.rv_chisq_pvalue<=0.01)&(rv.rv_renormalised_gof>4)))
out['nss_frac_peers']=float(np.mean(d.non_single_star>0))
print(json.dumps(out,indent=1)); json.dump(out,open('gaia_peers.json','w'),indent=1)
