# Gaia checks: (1) NSS two-body orbit (an SB1 orbit at the transit period = stellar companion);
# (2) RV scatter limit (rv_method_used=1 only; Katz+2023 formula, generalised from rvlimit.py via companion_gates.rv_gate);
# (3) quality indicators vs ~similar stars within 5 deg (G +-0.5, BP-RP +-0.15, parallax +-30%), percentiles.
import sys, io, requests, numpy as np, pandas as pd
from common import *
sys.path.insert(0, '/mnt/project-files/discovery-tess-planets/toi-revet/TIC279475441/scripts')
from companion_gates import rv_gate
U = 'https://gaia.ari.uni-heidelberg.de/tap/sync'
def tap(q, timeout=900):
    r = requests.post(U, data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=timeout); r.raise_for_status()
    if r.text.lstrip().startswith('<'): raise RuntimeError(r.text[:300])
    return pd.read_csv(io.StringIO(r.text))
tic = int(sys.argv[1]); tg = target(tic); st = load(tic, 'star.json'); sid = st['inputs']['gaia_dr3']; out = {}
try:
    n = tap(f"select * from gaiadr3.nss_two_body_orbit where source_id={sid}")
    out['nss'] = n.to_dict('records')
    for r in out['nss']:
        if np.isfinite(r.get('period', np.nan)):
            out['nss_period_ratio'] = float(r['period'] / tg['P'])
            if r.get('semi_amplitude_primary') is not None and np.isfinite(r['semi_amplitude_primary']):
                e = r.get('eccentricity') or 0; K = r['semi_amplitude_primary']
                fm = 1.0361e-7 * (1 - e ** 2) ** 1.5 * K ** 3 * r['period']
                M1 = st['M_sun'][1]
                # minimum companion mass from mass function (sin i = 1)
                from scipy.optimize import brentq
                m2 = brentq(lambda m: m ** 3 / (M1 + m) ** 2 - fm, 1e-4, 10)
                out['nss_mass_function'] = float(fm); out['nss_min_companion_msun'] = float(m2)
except Exception as ex: out['nss'] = 'UNMEASURED: ' + repr(ex)[:200]
g = st['gaia']
if g['rv_method'] == 1: out['rv_gate'] = rv_gate(g['rv_err'], g['rv_n'], st['M_sun'][1], tg['P'])
else: out['rv_gate'] = dict(outcome='unmeasured', reason=f"rv_method_used={g['rv_method']} (faint-star method): epoch scatter not recoverable from radial_velocity_error")
G0 = st['inputs']['G']; br = st['bp_rp']; plx = st['inputs']['plx_corr']
q = f"""select top 20000 source_id,ruwe,astrometric_excess_noise_sig,ipd_frac_multi_peak,ipd_gof_harmonic_amplitude,phot_bp_rp_excess_factor,
rv_amplitude_robust,radial_velocity_error,rv_nb_transits,rv_method_used,non_single_star from gaiadr3.gaia_source
where phot_g_mean_mag between {G0-0.5} and {G0+0.5} and bp_rp between {br-0.15} and {br+0.15} and parallax between {plx*0.7} and {plx*1.3}
and 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{g['ra']},{g['dec']},5))"""
try:
    d = tap(q); out['n_peers'] = len(d)
    T_ = dict(ruwe=g['ruwe'], astrometric_excess_noise_sig=g['aen_sig'], ipd_frac_multi_peak=g['ipd_frac_multi_peak'], ipd_gof_harmonic_amplitude=g['ipd_gof_harmonic_amplitude'],
              phot_bp_rp_excess_factor=g['bp_rp_excess'], rv_amplitude_robust=g['rv_amplitude_robust'], radial_velocity_error=g['rv_err'])
    for k, v in T_.items():
        a = d[k].dropna().values
        if v is None or not np.isfinite(v) or len(a) < 20: out[k] = dict(target=v, percentile=None); continue
        out[k] = dict(target=float(v), percentile=float(100 * np.mean(a < v)), p97_7=float(np.percentile(a, 97.7)), median=float(np.median(a)), n=int(len(a)))
    out['flags_above_97.7'] = [k for k in T_ if isinstance(out.get(k), dict) and out[k].get('percentile') is not None and out[k]['percentile'] > 97.7]
    out['nss_frac_peers'] = float(np.mean(d.non_single_star > 0))
except Exception as ex: out['peers'] = 'UNMEASURED: ' + repr(ex)[:200]
print(tic, json.dumps({k: v for k, v in out.items() if k != 'nss'}, default=str)[:1500]); print('NSS', str(out.get('nss'))[:600])
save(tic, 'gaia.json', out)
