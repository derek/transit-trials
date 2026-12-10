#!/usr/bin/env python3
"""TTS-0307 step 1+2: one star -> fit and screens on arms A, C (upside-down nulls), B (moons; rule mass and 3x heavier planets).
    python s01_fit_star.py <kepoi_name> <out_dir> [inputs.csv]
Needs DIPLO tools on sys.path (lccache, transit) and TTS-0306/scripts (planting code). Raw numbers only; s02 sets cutoffs."""
import hashlib, json, os, sys, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'TTS-0306', 'scripts'))
import lccache as lc
import s01_star as s1
import moonfit as mf
from transit import moons

N_NULL, N_B = 120, 6
RADII = (0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5)
RADII_HEAVY = RADII + (3.0,)          # needed to test prediction 4 (2.5-3 Earth radii around the heavier planets)
SEPS = (0.10, 0.25, 0.40)
HEAVY = 3.0
RULE = s1.mass_of


def load(row):
    tic = lc.tic_of_kic(int(row.kepid))
    if tic is None:
        raise RuntimeError('no TIC id for this KIC')
    D = lc.kepler_mission_lc(tic)
    if D is None:
        raise RuntimeError('no Kepler light curve')
    t = np.asarray(D['time'], float); f = np.asarray(D['pdcsap_flux'], float); q = np.asarray(D['quality'])
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    t, f = t[ok], f[ok]
    o = np.argsort(t); t, f = t[o], f[o]
    med = pd.Series(f).rolling(49, center=True, min_periods=10).median().to_numpy()
    sd = 1.4826 * np.nanmedian(np.abs(f - med))
    keep = ~(f - med > 5 * sd)
    return t[keep], f[keep], D.meta.get('sources_used')


def run_star(row, out, n_null=N_NULL, n_b=N_B, moon_cells=None, arms=('A', 'C', 'B', 'BH'), density=0.8, heavy=HEAVY):
    name = row.kepoi_name
    res = dict(kepoi=name, kepid=int(row.kepid), cdpp6=float(getattr(row, 'rrmscdpp06p0', float('nan'))), P=float(row.koi_period))
    T0 = time.time()
    try:
        t, f, src = load(row)
        res['sources_used'] = src
    except Exception as e:
        res['error'] = repr(e); json.dump(res, open(os.path.join(out, name + '.json'), 'w')); print(name, 'NOT READ', e); return res
    P = float(row.koi_period); t0 = float(row.koi_time0bk) + s1.BKJD_TO_BTJD
    s1.mass_of = RULE
    base = s1.make_case(row, kind='none')                     # the searcher's planet: rule mass, catalogue shape
    g = moons._geometry(base)
    H = moons.window_half_days(base) + max(1.0, 1.5 * g['dur_d'])
    n0 = int(np.floor((t.min() - t0) / P)) - 1; n1 = int(np.ceil((t.max() - t0) / P)) + 1
    res.update(rp_re=float(moons.HOSTS[base.host]['rp_re']), mass_me=float(moons.HOSTS[base.host]['mp_me']), dur_h=g['dur_d'] * 24, hill_half_d=g['hill_half_d'])

    def epochs(off):
        tc = t0 + P * (np.arange(n0, n1 + 1) + off)
        return tc[(tc > t.min() - H) & (tc < t.max() + H)]
    rng = np.random.default_rng(np.random.SeedSequence([307, int(row.kepid)]))
    f_up = 2.0 - f
    cases = []

    def run(arm, ff, off, kind, rad=0.0, sep=0.0, sepbin=0.0, ratio=False, planet=True, scale=1.0):
        s1.mass_of = (lambda rp: RULE(rp) * scale)             # the planted truth's planet mass
        c = s1.make_case(row, kind=kind, moon_re=rad, sep_hill=sep, sep_bin=sepbin, moon_density=density,
                         phase0=float(rng.uniform(0, 2 * np.pi)), incl_deg=float(rng.uniform(0, 30)), seed=int(rng.integers(1, 2 ** 31)))
        phys = moons.physical(c)
        qtrue = float(moons._geometry(c)['q']) if kind == 'moon' else 0.0
        tc = epochs(off)
        f2 = ff * s1.planted(c, t, tc, ratio_to=ratio) if (planet and phys) else ff
        s1.mass_of = RULE
        b0 = s1.make_case(row, kind='none')                    # searcher's case again (HOSTS entry back to the rule mass)
        if kind == 'moon' and not phys:
            return
        r = dict(arm=arm, off=float(off), kind=kind, moon_re=rad, sep_bin=sepbin, sep=float(sep), q=qtrue, phase0=c.phase0, incl=c.incl_deg, seed=c.seed)
        scr = s1.screen(dict(t=t, f=f2), tc, b0)
        r.update({'s_' + k: v for k, v in scr.items()})
        ft = mf.fit(mf.prepare(t, f2, tc, b0))
        r.update(fit_dchi2=ft.get('dchi2'), fit_n=ft.get('n_used'), fit_q=ft.get('q'), fit_moon_re=ft.get('moon_re'), fit_tm=ft.get('t_m'), fit_am=ft.get('a_m'))
        cases.append(r)
    if 'A' in arms:
        run('A', f, 0.0, 'none', planet=False)
    if 'C' in arms:
        for i in range(n_null):
            band = i % 4                                       # four bands of epoch offset, for the four-fold check
            lo = 0.15 + band * 0.175
            run('C%d' % band, f_up, rng.uniform(lo, lo + 0.175), 'none')
    cells = moon_cells
    for arm, scale, radii in (('B', 1.0, RADII), ('BH', heavy, RADII_HEAVY)):
        if arm not in arms:
            continue
        for rad, sb in (cells if cells else [(r_, s_) for r_ in radii for s_ in SEPS]):
            for i in range(n_b):
                jit = float(np.exp(rng.uniform(-.25, .25)))
                run(arm, f, 0.0, 'moon', rad, sb * jit, sb, ratio=True, scale=scale)
    res['cases'] = cases
    res['n_transits_in_span'] = int(len(epochs(0.0)))
    res['seconds'] = round(time.time() - T0)
    key = json.dumps([{k: c[k] for k in ('arm', 'off', 'kind', 'moon_re', 'sep_bin', 'sep', 'phase0', 'incl', 'seed')} for c in cases], sort_keys=True)
    res['answer_key_sha256'] = hashlib.sha256(key.encode()).hexdigest()
    json.dump(res, open(os.path.join(out, name + '.json'), 'w'))
    print(name, 'ok', len(cases), 'cases', res['seconds'], 's', flush=True)
    return res


if __name__ == '__main__':
    name, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    inp = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', '..', 'TTS-0306', 'data', 'koi_inputs.csv')
    row = next(r for r in pd.read_csv(inp).itertuples() if r.kepoi_name == name)
    run_star(row, out)
