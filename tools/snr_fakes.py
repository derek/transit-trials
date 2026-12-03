"""Fake planets sized to each star's own noise, so a recovery rate measures the search and tests, not the stars.

Why (thread "Fix weak fake-planet recovery in leftovers", 3 Dec 2026): NASA leftovers batches 1-4 (TTS-0137, 0145,
0149, 0154) planted fakes of 1-4 Earth radii and found only 2-12 of 40. Rebuilding all 160 showed half of them
(80/160) would show at less than 7 times the noise in the cleaned light curve: no search could find them, so the
rate mostly measured how faint and Sun-sized these stars are, not whether anything is broken. A size drawn from the
expected signal-to-noise (SNR) instead makes every fake findable in principle, and the found fraction then says
whether the search and the cheap tests work on this kind of star. Report it next to the physical-size number, never
instead of it.

    from snr_fakes import draw
    kw, info = draw(L, star, rng)           # kw -> transit.inject.transit(L, **kw)

    # a hunt's run (in its work folder; one process per core, K = 0..N-1):
    python3 <repo>/tools/snr_fakes.py sample.csv K N PER_PROCESS SEED   -> run/snr_fakes_K.jsonl

The run plants each fake, searches with DIPLO's unchanged search (full period range) and, for the strongest peak within
1% of the planted period (or half or twice it), records its score and the cheap tests (periodic_gates_v8, as the
batch). "found" = above the frozen cutoff of its mode; summarise with `--summary run/snr_fakes_*.jsonl`.

Measurement only: it never changes how a signal is found or judged.
"""
import sys
import numpy as np
from transit import periodic

SNR_RANGE = (7.0, 30.0)     # expected SNR of the planted dip in the searched (cleaned, 15-min) light curve
B_MAX = 0.9


def star_size(star):
    """(radius, mass) in solar units, or (None, None) when the TIC has no radius: such fakes can't be sized."""
    r, m = star.get('rad'), star.get('mass')
    r = r if r is not None and np.isfinite(r) else None
    m = m if m is not None and np.isfinite(m) else (r if r is not None else None)
    return r, m


def draw(L, star, rng, snr=SNR_RANGE, pmin=0.5, pmax=30.0, prepped=None):
    """One fake planet whose dip would stand `snr` (log-uniform) times above the noise. Period log-uniform from
    pmin to the shorter of pmax and the search's own longest period for this light curve (3 dips must fit).
    Returns (kw for inject.transit incl. t0, info with the planned SNR, size, depth and duration).
    Raises ValueError when the star has no TIC radius or the light curve is too short for pmin."""
    R, M = star_size(star)
    if R is None:
        raise ValueError('no TIC radius: fake planets cannot be sized for this star')
    t, f, sd, _ = prepped if prepped is not None else periodic.prep(L, star=star)
    top = min(pmax, periodic.max_period(t))
    if top <= pmin:
        raise ValueError(f'light curve too short: longest searchable period {top:.2f} d')
    P = float(np.exp(rng.uniform(np.log(pmin), np.log(top))))
    b = float(rng.uniform(0, B_MAX))
    a_rs = float(4.2066 * P ** (2 / 3) * M ** (1 / 3) / R)
    t0 = float(rng.uniform(t[0], t[0] + P))
    target = float(np.exp(rng.uniform(np.log(snr[0]), np.log(snr[1]))))
    kw = dict(P=P, t0=t0, rp_rs=0.02, a_rs=a_rs, b=b)
    for _ in range(4):            # depth ~ k^2, but limb darkening and 15-min smearing bend it: settle by iteration
        now = expected_snr(L, star, kw, prepped=(t, f, sd, None))
        if now <= 0:
            raise ValueError('no data inside the planted dips')
        kw['rp_rs'] = float(kw['rp_rs'] * np.sqrt(target / now))
    k = kw['rp_rs']
    chord = np.sqrt(max((1 + k) ** 2 - b ** 2, 0.0))
    dur_h = float(P * 24 / np.pi * np.arcsin(min(1.0, chord / a_rs)))
    info = dict(planned_snr=target, rp_re=float(k * R * 109.1), depth=float(k * k), dur_h=dur_h, sd=float(sd),
                star_radius=R)
    return kw, info


def expected_snr(L, star, kw, prepped=None):
    """Expected SNR of a planned dip in the searched light curve: root of the summed squared dip over the noise per
    15-min bin (the matched-filter strength; for a box dip this is depth / noise x root of the in-dip bins)."""
    t, f, sd, _ = prepped if prepped is not None else periodic.prep(L, star=star)
    from transit import inject
    d = 1 - inject.transit(dict(t=t, f=np.ones_like(t)), **kw)['f']
    return float(np.sqrt(np.sum(d * d)) / sd)


CUTOFFS = dict(semi=12.0, coherent=14.86)      # periodic_gates_v8 frozen null cutoffs (calibration/periodic_gates_v8.yaml)


def run(sample, K, N, per, seed, gates_version=8):
    import json, os
    import pandas as pd
    import gates
    from transit import data, inject, vet as _vet
    from transit.outcome import jsonable
    cal = gates.load('periodic_gates', gates_version)
    tics = pd.read_csv(sample).iloc[:, 0].astype(int).tolist()[K::N]
    rng = np.random.default_rng(seed * 100 + K)
    os.makedirs('run', exist_ok=True)
    with open(f'run/snr_fakes_{K}.jsonl', 'a') as out:
        for _ in range(per):
            tic = int(rng.choice(tics))
            try:
                L = data.load(tic); st = data.star(tic, gaia=False)
                pre = periodic.prep(L, star=st)
                kw, info = draw(L, st, rng, prepped=pre)
                L2 = inject.transit(L, **kw)
                r = periodic.search(L2, st)
                hit = next((p for p in sorted(r.get('peaks', []), key=lambda p: -p['sde'])
                            if any(abs(p['P'] / (kw['P'] * f) - 1) < 0.01 for f in (0.5, 1, 2))), None)
                row = dict(tic=tic, **{k: v for k, v in kw.items()}, **info, matched=hit is not None,
                           found=bool(hit and hit['sde'] > CUTOFFS[hit['mode']]))
                if hit is not None:
                    V = _vet.measure(L2, st, hit, prepped=periodic.prep(L2, star=st))
                    res = gates.evaluate(V, st, [], [], cal)
                    fails = [o[0] for o in res.outcomes if o[1] != 'pass' and not o[0].startswith('G0')]
                    row.update(sde=hit['sde'], mode=hit['mode'], fails=fails, passed=row['found'] and not fails)
            except ValueError as e:                 # star can't take a sized fake: counted, never as a miss
                row = dict(tic=tic, skipped=str(e))
            except Exception as e:                  # outage etc.: not measured
                row = dict(tic=tic, error=f'{type(e).__name__}: {e}')
            out.write(json.dumps(jsonable(row)) + '\n'); out.flush()


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 1.0)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / 2 / n) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return (max(0.0, c - h), min(1.0, c + h))


def summary(paths):
    import json
    rows = [json.loads(l) for p in paths for l in open(p)]
    ok = [r for r in rows if 'skipped' not in r and 'error' not in r]
    out = dict(planted=len(ok), skipped=sum('skipped' in r for r in rows), not_measured=sum('error' in r for r in rows))
    for key in ('found', 'passed'):
        k = sum(bool(r.get(key)) for r in ok)
        out[key] = k; out[key + '_95'] = [round(x, 2) for x in wilson(k, len(ok))]
    fails = {}
    for r in ok:
        if r.get('found') and r.get('fails'):
            fails[r['fails'][0]] = fails.get(r['fails'][0], 0) + 1
    out['found_failed_first'] = fails
    return out


if __name__ == '__main__':
    import json
    if sys.argv[1] == '--summary':
        print(json.dumps(summary(sys.argv[2:]), indent=1))
    else:
        run(sys.argv[1], *map(int, sys.argv[2:6]))
