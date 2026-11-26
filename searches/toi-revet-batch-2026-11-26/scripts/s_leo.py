# LEO-Vetter (Kunimoto et al. 2025) on QLP and TESS-SPOC (generalised from toi-revet/TIC279475441/scripts/leo.py).
# usage: s_leo.py <TIC> [inject]  inject in {none,empty,oddeven,secondary,vshape,big}: go-red controls.
import sys, numpy as np
from common import *
from leo_vetter.main import TCELightCurve
from leo_vetter.stellar import quadratic_ldc
from leo_vetter.thresholds import check_thresholds
tic = int(sys.argv[1]); inj = sys.argv[2] if len(sys.argv) > 2 else 'none'
tg = target(tic); st = load(tic, 'star.json'); P, T0, D = tg['P'], tg['T0'], tg['dur_h'] / 24; dep = tg['depth_ppm'] * 1e-6
Teff = float(st['inputs']['Teff'].split('+')[0]); lg = st['logg'][1]; u1, u2 = quadratic_ldc(Teff, lg)
sd = lambda q: (q[2] - q[0]) / 2
star = dict(tic=tic, rad=st['R_sun'][1], e_rad=sd(st['R_sun']), mass=st['M_sun'][1], e_mass=sd(st['M_sun']), Teff=Teff, e_Teff=150., logg=lg, e_logg=sd(st['logg']),
            rho=st['rho_cgs'][1] / 1.408, e_rho=sd(st['rho_cgs']) / 1.408, u1=float(u1), u2=float(u2))
H = held_out_sector(tg); out = {}
for src in ['qlp', 'tess-spoc']:
    z = detrended(tic, src)
    if z is None: continue
    t, f, s, c = z['t'], z['f'].copy(), z['sector'], z['cad']; o = np.argsort(t); t, f, s, c = t[o], f[o], s[o], c[o]
    if inj != 'none':   # controls: real transits masked so only the fake signal is present
        f[np.abs(phase(t, P, T0)) < 1.0 * D] = np.nan
    x = phase(t, P, T0); n = np.round((t - T0) / P).astype(int)
    xs = phase(t, P, T0 + 0.25 * P)  # fake signal centred a quarter-period away
    if inj == 'oddeven': f[(np.abs(xs) < 0.5 * D) & (n % 2 == 0)] -= 2.5 * dep; f[(np.abs(xs) < 0.5 * D) & (n % 2 == 1)] -= 0.5 * dep
    if inj == 'secondary': f[np.abs(xs) < 0.5 * D] -= dep; f[np.abs(phase(t, P, T0 + 0.75 * P)) < 0.5 * D] -= 0.5 * dep
    if inj == 'vshape': f *= 1 - 2 * dep * np.clip(1 - np.abs(xs) / (0.5 * D), 0, None)
    if inj == 'big': f[np.abs(xs) < 0.5 * D] *= 0.97
    g = np.isfinite(f); t, f, s, c = t[g], f[g], s[g], c[g]
    e = np.empty_like(f)
    for cc in np.unique(c):
        m = c == cc; e[m] = 1.4826 * np.median(np.abs(f[m] - np.median(f[m])))
    T0u = T0 + 0.25 * P if inj not in ('none', 'empty') else T0
    subsets = [('all', np.ones(len(t), bool))] + ([('held out', s >= H)] if inj == 'none' and H and (s >= H).sum() > 500 else [])
    for lab, m in subsets:
        key = f'{src}:{lab}'
        try:
            tl = TCELightCurve(tic, t[m], f[m], f[m], e[m], P, T0u, D)
            tl.compute_flux_metrics(star, verbose=False)
            import io, contextlib
            b1, b2 = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(b1): fa = check_thresholds(tl.metrics, 'FA', verbose=True)
            with contextlib.redirect_stdout(b2): fp = check_thresholds(tl.metrics, 'FP', verbose=True)
            keys = ['MES', 'N_transit', 'SHP', 'DMM', 'max_SES', 'CHI', 'sig_pri', 'sig_sec', 'sig_ter', 'sig_pos', 'Fred', 'FA1', 'FA2', 'sig_oe', 'SWEET_Ntran', 'V_shape', 'ror', 'b', 'rho', 'Rp', 'dep', 'a_Rs', 'tdur', 'Fpri', 'Fsec']
            out[key] = {k: (float(tl.metrics[k]) if k in tl.metrics and np.ndim(tl.metrics[k]) == 0 else None) for k in keys}
            out[key]['FA_flag'] = bool(fa); out[key]['FP_flag'] = bool(fp)
            out[key]['FA_reasons'] = b1.getvalue().strip() if fa else ''; out[key]['FP_reasons'] = b2.getvalue().strip() if fp else ''
        except Exception as ex: out[key] = dict(error=repr(ex)[:300])
        print(tic, inj, key, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in out[key].items() if b is not None and a in ('MES', 'N_transit', 'sig_oe', 'sig_sec', 'FA_flag', 'FP_flag', 'FA_reasons', 'FP_reasons', 'error')}, flush=True)
save(tic, f'leo_{inj}.json', out)
