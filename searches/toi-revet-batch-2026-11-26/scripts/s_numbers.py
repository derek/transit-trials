# Collect every headline number for one target from the raw JSON outputs into numbers.json and numbers.md
# (each number names its source file). usage: s_numbers.py <TIC>
import sys, glob, numpy as np
from common import *
sys.path.insert(0, '/mnt/project-files/discovery-tess-planets/toi-revet/TIC279475441/scripts')
from companion_gates import ellipsoidal_gate
tic = int(sys.argv[1]); tg = target(tic); W = wdir(tic); N = {}; src_of = {}
def put(k, v, src): N[k] = v; src_of[k] = src
st = load(tic, 'star.json'); put('star_R', st['R_sun'], 'data/star.json'); put('star_M', st['M_sun'], 'data/star.json'); put('star_rho', st['rho_cgs'], 'data/star.json')
put('star_evolved', st['evolved'], 'data/star.json'); put('dist_pc', st['dist_pc'], 'data/star.json'); put('teff', st['inputs']['Teff'], 'data/star.json')
put('gaia_G', st['inputs']['G'], 'data/star.json'); put('ruwe', st['gaia']['ruwe'], 'data/star.json'); put('tic_contratio', st['tic_values'].get('contratio'), 'data/star.json')
b = load(tic, 'basic.json'); pr = load(tic, 'prep.json')
for s in ['qlp', 'tess-spoc']:
    if s not in b: continue
    o = b[s]; put(f'{s}_sectors', len(pr[s]['sectors']), 'data/prep.json'); put(f'{s}_fetched_utc', pr[s]['fetched_utc'], 'data/prep.json')
    put(f'{s}_depth', [o['all']['depth_ppm'], o['all']['err_ppm']], 'data/basic.json'); put(f'{s}_ntransits', o['all']['n_transits'], 'data/basic.json')
    put(f'{s}_odd_even_sigma', o.get('odd_even_sigma'), 'data/basic.json'); put(f'{s}_odd', [o['odd']['depth_ppm'], o['odd']['err_ppm']], 'data/basic.json'); put(f'{s}_even', [o['even']['depth_ppm'], o['even']['err_ppm']], 'data/basic.json')
    put(f'{s}_sec05', [o['secondary_0.5']['depth_ppm'], o['secondary_0.5']['err_ppm']], 'data/basic.json'); put(f'{s}_sec_scan', o['secondary_scan'], 'data/basic.json')
    put(f'{s}_consistency', o['all']['median_single'] / o['all']['mean_single'] if o['all']['mean_single'] else None, 'data/basic.json')
    put(f'{s}_per_sector_chi2r', o['per_sector_chi2r'], 'data/basic.json')
    if o.get('held_out'): put(f'{s}_held_out', [o['held_out']['depth_ppm'], o['held_out']['err_ppm'], o['held_out']['n_transits'], o['held_out_diff_sigma']], 'data/basic.json')
    f = load(tic, f'fit_{s}.json')
    if f and 'k' in f:
        for k in ['k', 'b', 'rho_star_cgs', 'T14_h', 'Rp_earth', 'grazing_frac', 'rho_tension_sigma_log', 'k_p99', 't0_btjd']: put(f'{s}_fit_{k}', f[k], f'data/fit_{s}.json')
    e0 = load(tic, f'ellip_{s}_inj0.json'); e3 = load(tic, f'ellip_{s}_inj300.json')
    if e0 and f and 'a_R' in f:
        put(f'{s}_ellip', [e0['A_ell_ppm'], e0['A_ell_err_ppm']], f'data/ellip_{s}_inj0.json')
        if e3: put(f'{s}_ellip_inj300', e3['A_ell_ppm'], f'data/ellip_{s}_inj300.json')
        aR = (6.674e-8 * st['rho_cgs'][1] * (tg['P'] * 86400) ** 2 / (3 * np.pi)) ** (1 / 3)
        put(f'{s}_ellip_gate', ellipsoidal_gate(e0['A_ell_ppm'], e0['A_ell_err_ppm'], aR, st['M_sun'][1]), f'data/ellip_{s}_inj0.json + star.json')
g = load(tic, 'gaia.json'); put('gaia_rv_gate', g.get('rv_gate'), 'data/gaia.json'); put('gaia_nss_period_ratio', g.get('nss_period_ratio'), 'data/gaia.json')
put('gaia_nss_min_companion_msun', g.get('nss_min_companion_msun'), 'data/gaia.json'); put('gaia_flags_above_97.7', g.get('flags_above_97.7'), 'data/gaia.json')
put('ruwe_percentile', (g.get('ruwe') or {}).get('percentile'), 'data/gaia.json'); put('n_gaia_peers', g.get('n_peers'), 'data/gaia.json')
if g.get('nss'): put('gaia_nss', {k: g['nss'][0][k] for k in ['nss_solution_type', 'period', 'period_error', 'eccentricity', 'semi_amplitude_primary', 'semi_amplitude_primary_error', 'significance']}, 'data/gaia.json')
x = load(tic, 'xmatch.json'); put('toi_fetched_utc', x['toi_fetched_utc'], 'data/xmatch.json'); put('period_matches_on_other_stars', x['period_matches_on_other_stars'], 'data/xmatch.json')
put('tces_on_target', x.get('tces_on_target'), 'data/xmatch.json'); put('vsx_n_5arcmin', x.get('vsx_n'), 'data/xmatch.json')
for tag in ['none', 'target', 'nbr']:
    p = load(tic, f'pix_{tag}.json')
    if not p: continue
    s = p['summary']
    if 'best_host' not in s: put(f'pix_{tag}', 'unmeasured: ' + str(s.get('reason')), f'data/pix_{tag}.json'); continue
    put(f'pix_{tag}', dict(n_sectors=len(s['sectors_used']), offset=s['offset'], err=s['err'], offset_sigma=s['offset_sigma'], best_is_target=s['best_host']['is_target'],
                           best=s['best_host'], target_dchi2=s['target_dchi2_vs_best'], next_other=s['next_best_other'], psf_depth=[s['psf_depth_ppm'], s['psf_depth_err_ppm']],
                           not_excluded=s['not_excluded_dchi2_lt9'], crowded_sectors=sum(1 for q in p['sectors'] if q.get('crowded'))), f'data/pix_{tag}.json')
# faint-neighbour limit
dep = (b.get('tess-spoc') or b['qlp'])['all']['depth_ppm'] * 1e-6
dmax = -2.5 * np.log10(dep); put('faint_neighbour_dmag_max', dmax, 'data/basic.json')
gc = lc.gaia_cone(ra=st['gaia']['ra'], dec=st['gaia']['dec'], radius_arcsec=120); gc = gc[(gc.phot_g_mean_mag - st['inputs']['G'] <= dmax) & (gc.sep_arcsec > 0.5)]
hs = os.path.join(W, 'hostfit_none.csv')
if os.path.exists(hs):
    import pandas as pd
    h = pd.read_csv(hs, dtype={'source_id': str}); gc = gc.assign(sid=gc.source_id.astype('int64').astype(str))
    m = gc.merge(h[['source_id', 'dchi2_vs_best']], left_on='sid', right_on='source_id', how='left')
    put('faint_neighbour_candidates', [dict(source_id=r.sid, G=float(r.phot_g_mean_mag), sep=float(r.sep_arcsec), dchi2=None if pd.isna(r.dchi2_vs_best) else float(r.dchi2_vs_best)) for r in m.itertuples()], 'data/hostfit_none.csv + Gaia cone')
for s in ['qlp', 'tess-spoc']:
    L = load(tic, 'leo_none.json')
    if L:
        for k, v in L.items(): put(f'leo_{k}', {a: v.get(a) for a in ['MES', 'N_transit', 'sig_oe', 'sig_sec', 'FA_flag', 'FP_flag', 'FA_reasons', 'FP_reasons', 'error'] if a in v}, 'data/leo_none.json')
    break
for fn in sorted(glob.glob(os.path.join(W, 'host3_*.json'))):
    h = json.load(open(fn)); k = os.path.basename(fn)[:-5]
    put(k, dict(excluded_sectors=h.get('excluded_sectors', ''), sectors=h['sectors'], best=h['best'], target_dchi2_vs_best=h['target_dchi2_vs_best'], target_dchi2_vs_nodip=h['target_dchi2_vs_nodip'],
                next_other=h['next_other'], not_excluded=[(round(x['phot_g_mean_mag'], 2), round(x['sep'], 1)) for x in h['not_excluded_dchi2_lt9']], per_sector_det=h['per_sector_det']), f'data/{k}.json')
nl = load(tic, 'nbrlc.json')
if nl: put('neighbour_lightcurves', nl, 'data/nbrlc.json')
for inj in ['empty', 'oddeven', 'secondary', 'vshape', 'big']:
    L = load(tic, f'leo_{inj}.json')
    if L: put(f'leo_goRed_{inj}', {k: (v.get('error') and 'error (counts as caught)') or dict(FA=v.get('FA_flag'), FP=v.get('FP_flag')) for k, v in L.items()}, f'data/leo_{inj}.json')
T = [load(tic, f'tri_s{i}.json') for i in (1, 2, 3)]; T = [t for t in T if t and 'FPP' in t]
if T: put('triceratops_fpp', [t['FPP'] for t in T], 'data/tri_s*.json'); put('triceratops_nfpp', [t['NFPP'] for t in T], 'data/tri_s*.json')
for s in ['qlp', 'tess-spoc']:
    h = load(tic, f'hosts_{s}.json')
    if h: put(f'hosts_{s}', dict(allowed_rho=h['allowed_rho_range_dchi2_lt9'], target=h['target'], excluded=h['excluded_Mc_dchi2_gt25'], disfavoured=h['disfavoured_Mc_dchi2_gt9']), f'data/hosts_{s}.json')
save(tic, 'numbers.json', dict(values=N, sources=src_of))
with open(os.path.join(W, 'numbers.md'), 'w') as fh:
    fh.write(f"# Numbers for TOI-{tg['toi']:.2f} (TIC {tic})\n\nEvery number below is recomputed from the raw output file named next to it (paths relative to this folder). Generated by `scripts/s_numbers.py`.\n\n| Quantity | Value | Source |\n| --- | --- | --- |\n")
    for k, v in N.items():
        vv = json.dumps(v, default=str)
        fh.write(f"| {k} | {vv[:400]} | `{src_of[k]}` |\n")
print('wrote', len(N), 'numbers')
