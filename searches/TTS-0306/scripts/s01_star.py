#!/usr/bin/env python3
"""TTS-0306 step 1: one star -> screens for arms A (real), B (real + moon), C (upside-down null, set/check, plus right-side-up), D (upside-down + fake planet + moon).
    python s01_star.py <kepoi_name> <out_dir>   (needs DIPLO Kepler reader on PYTHONPATH: /path/to/diplo/tools; LCCACHE_ROOT)
Writes <out_dir>/<kepoi>.json: raw screen numbers for every case and the answer key. No cutoffs here; s02 sets them.
"""
import hashlib, json, os, sys, time
import numpy as np, pandas as pd
import lccache as lc
from transit import moons, moon_screens as ms

HERE = os.path.dirname(os.path.abspath(__file__))
BKJD_TO_BTJD = -2167.0
RADII, SEPS = (0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0), moons.SEPARATIONS   # finer than PR 98's grid: a real host's mass cap leaves few cells
N_SET, N_CHECK, N_UP, N_B, N_D = 200, 200, 60, 20, 10      # draws; moons: per (radius, distance) cell


def mass_of(rp):
    return float(min((rp / 0.9) ** (1 / 0.589), 317.8))


def make_case(row, **kw):
    P, ror, srad = float(row.koi_period), float(row.koi_ror), float(row.koi_srad)
    key = 'KOI_' + row.kepoi_name
    rp = ror * srad * 109.076
    moons.HOSTS[key] = dict(rp_re=rp, mp_me=mass_of(rp), P=P)
    a_au = float(row.koi_dor) * srad / moons.AU_RSUN
    m_star = a_au ** 3 / (P / 365.25) ** 2
    return moons.Case(host=key, r_star=srad, m_star=m_star, b=float(row.koi_impact), t0=0.0, **kw)


def planted(c, t, tc, ratio_to=None):
    """Flux multiplier on grid t for the planet (+moon) at transit times tc. If ratio_to is True: planet-with-moon over planet-alone (arm B)."""
    g = moons._geometry(c)
    P = g['P']
    q = g['q'] if c.kind == 'moon' else 0.0
    ph = c.phase0 + 2 * np.pi * (tc - tc[0]) / (g['t_m'] if g['t_m'] > 0 else 1.0)
    tm = g['t_m'] if g['t_m'] > 0 else 1.0
    w = 2 * np.pi / tm
    rel_x = g['a_m_rs'] * np.cos(ph); rel_y = g['a_m_rs'] * np.sin(ph) * np.sin(np.radians(c.incl_deg))
    vrel_x = -g['a_m_rs'] * w * np.sin(ph)
    dt_p = (q / (1 + q)) * rel_x / g['v_p']; s_p = np.clip(1 - (q / (1 + q)) * vrel_x / g['v_p'], .2, 5)
    b_p = np.abs(c.b - (q / (1 + q)) * rel_y)
    dt_m = -rel_x / ((1 + q) * g['v_p']); s_m = np.clip(1 + vrel_x / ((1 + q) * g['v_p']), .2, 5); b_m = np.abs(c.b + rel_y / (1 + q))
    k_m = c.moon_re * moons.REARTH_RSUN / c.r_star
    Hs = moons.window_half_days(c) + 1.5
    mult = np.ones(len(t))
    for i, x in enumerate(tc):
        sel = np.abs(t - x) < Hs + .5
        if not sel.any():
            continue
        ts = t[sel]
        fp = moons._body(ts, x + dt_p[i], P / s_p[i], g['k'], g['a_rs'], b_p[i], c.u)
        fm = moons._body(ts, x + dt_m[i], P / s_m[i], k_m, g['a_rs'], b_m[i], c.u) if (c.kind == 'moon' and b_m[i] < 1 + k_m) else 1.0
        m = fp * fm
        if ratio_to:
            m = m / moons._body(ts, x, P, g['k'], g['a_rs'], c.b, c.u)
        mult[sel] = m
    return mult


def screen(L, tc, c):
    g = moons._geometry(c)
    r = ms.screens(L, tc, g['dur_d'], moons.planet_template(c), moons.window_half_days(c))
    return {k: (None if v is None else float(v)) for k, v in r.items()}


def main():
    name, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    row = next(r for r in pd.read_csv(os.path.join(HERE, '..', 'data', 'koi_inputs.csv')).itertuples() if r.kepoi_name == name)
    res = dict(kepoi=name, kepid=int(row.kepid), cdpp6=float(row.rrmscdpp06p0), P=float(row.koi_period), rp_re=float(row.koi_ror * row.koi_srad * 109.076))
    t_start = time.time()
    try:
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
        # drop flares / cosmic rays: points > 5 sigma above a 1-day running median (never dim points)
        med = pd.Series(f).rolling(49, center=True, min_periods=10).median().to_numpy()
        sd = 1.4826 * np.nanmedian(np.abs(f - med))
        keep = ~(f - med > 5 * sd)
        res['n_clipped_bright'] = int((~keep).sum()); t, f = t[keep], f[keep]
        res['sources_used'] = D.meta.get('sources_used')
    except Exception as e:
        res['error'] = repr(e); json.dump(res, open(os.path.join(out, name + '.json'), 'w')); print(name, 'NOT READ', e); return
    P = float(row.koi_period); t0 = float(row.koi_time0bk) + BKJD_TO_BTJD
    n0 = int(np.floor((t.min() - t0) / P)) - 1; n1 = int(np.ceil((t.max() - t0) / P)) + 1
    base = make_case(row, kind='none')
    g = moons._geometry(base)
    H = moons.window_half_days(base) + max(1.0, 1.5 * g['dur_d'])
    res.update(dur_h=g['dur_d'] * 24, hill_half_d=g['hill_half_d'], window_half_d=moons.window_half_days(base), mass_me=moons.HOSTS['KOI_' + name]['mp_me'])

    def epochs(off):
        tc = t0 + P * (np.arange(n0, n1 + 1) + off)
        return tc[(tc > t.min() - H) & (tc < t.max() + H)]
    real_tc = epochs(0.0)
    res['n_transits_in_span'] = int(len(real_tc))
    rng = np.random.default_rng(np.random.SeedSequence([306, int(row.kepid)]))
    L = lambda ff: dict(t=t, f=ff)
    f_up = 2.0 - f
    cases = []     # answer key

    def run(arm, ff, off, kind, rad=0.0, sep=0.0, sepbin=0.0, ratio=False, planet=True):
        c = make_case(row, kind=kind, moon_re=rad, sep_hill=sep, sep_bin=sepbin, moon_density=0.8,
                      phase0=float(rng.uniform(0, 2 * np.pi)), incl_deg=float(rng.uniform(0, 30)), seed=int(rng.integers(1, 2 ** 31)))
        if kind == 'moon' and not moons.physical(c):
            return
        tc = epochs(off)
        f2 = ff * planted(c, t, tc, ratio_to=ratio) if planet else ff
        r = screen(L(f2), tc, c)
        cases.append(dict(q=float(moons._geometry(c)['q']) if kind == 'moon' else 0.0, arm=arm, off=float(off), kind=kind, moon_re=rad, sep_bin=sepbin, sep=float(sep), phase0=c.phase0, incl=c.incl_deg, seed=c.seed, **r))

    # A: real, nothing planted
    run('A', f, 0.0, 'none', planet=False)
    # C: upside-down nulls: set half offsets 0.15-0.50, check half 0.50-0.85; right-side-up control
    for i in range(N_SET):
        run('C_set', f_up, rng.uniform(.15, .5), 'none')
    for i in range(N_CHECK):
        run('C_check', f_up, rng.uniform(.5, .85), 'none')
    for i in range(N_UP):
        run('C_rsu', f, rng.uniform(.15, .85), 'none')
    # B and D: moons
    for rad in RADII:
        for sb in SEPS:
            for i in range(N_B):
                jit = float(np.exp(rng.uniform(-.25, .25)))
                run('B', f, 0.0, 'moon', rad, sb * jit, sb, ratio=True)
            for i in range(N_D):
                jit = float(np.exp(rng.uniform(-.25, .25)))
                run('D', f_up, rng.uniform(.5, .85), 'moon', rad, sb * jit, sb)
    res['cases'] = cases
    res['seconds'] = round(time.time() - t_start)
    key = json.dumps([{k: v for k, v in c.items() if k in ('arm', 'off', 'kind', 'moon_re', 'sep_bin', 'sep', 'phase0', 'incl', 'seed')} for c in cases], sort_keys=True)
    res['answer_key_sha256'] = hashlib.sha256(key.encode()).hexdigest()
    json.dump(res, open(os.path.join(out, name + '.json'), 'w'))
    print(name, 'ok', len(cases), 'cases', res['seconds'], 's')


if __name__ == '__main__':
    main()
