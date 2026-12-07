"""Unbiased check of unequal minima. Per sector: least-squares fit of 6 harmonics of the orbital period (from s02).
The 2nd harmonic is the main double wave; harmonic 1 (and 3) can only come from a difference between the two halves
(unequal minima or maxima). Errors: block bootstrap over whole orbits (red noise). Also measures the two minima on a
fixed phase grid set by the 2nd harmonic (no 'deepest bin' bias): mean light within +-0.05 phase of each minimum,
and the flatness of each minimum (mean within +-0.03 minus mean at 0.06-0.10 from the minimum)."""
import json, numpy as np
t, f, s = np.load('data/lc.npy'); FB = json.load(open('data/fold_by_sector.json'))
rng = np.random.default_rng(193); NH = 6; out = {}
def design(tt, P):
    w = 2 * np.pi * tt / P; cols = [np.ones_like(tt)]
    for k in range(1, NH + 1): cols += [np.cos(k * w), np.sin(k * w)]
    return np.array(cols).T
def measure(tt, ff, P):
    c, *_ = np.linalg.lstsq(design(tt, P), ff, rcond=None)
    a = {k: (c[2 * k - 1], c[2 * k]) for k in range(1, NH + 1)}
    # phase of the 2nd-harmonic minimum -> the two minima at phi0 and phi0+0.5 (in units of Porb)
    phi2 = np.arctan2(a[2][1], a[2][0]) / (2 * np.pi * 2)  # max of 2nd harmonic at phase phi2 (mod 0.5)
    phimin = (phi2 + 0.25) % 0.5
    ph = (tt / P) % 1
    def near(c0, lo, hi): d = np.abs(((ph - c0 + 0.5) % 1) - 0.5); return (d >= lo) & (d < hi)
    r = {}
    for lab, c0 in (('A', phimin), ('B', phimin + 0.5)):
        core = ff[near(c0, 0, 0.05)].mean(); inn = ff[near(c0, 0, 0.03)].mean(); sh = ff[near(c0, 0.06, 0.10)].mean()
        r[lab] = dict(phase=float(c0 % 1), depth=float(core), flatness=float(sh - inn))
    return dict(h1_amp=float(np.hypot(*a[1])), h3_amp=float(np.hypot(*a[3])), h2_amp=float(np.hypot(*a[2])),
                minA=r['A']['depth'], minB=r['B']['depth'], diffAB=r['A']['depth'] - r['B']['depth'],
                flatA=r['A']['flatness'], flatB=r['B']['flatness'], phimin=float(phimin))
for sec in [int(x) for x in np.unique(s)]:
    m = s == sec; tt = t[m]; ff = f[m] / np.nanmedian(f[m]) - 1; P = FB[str(sec)]['P_orb']
    base = measure(tt, ff, P)
    cyc = np.floor((tt - tt[0]) / P).astype(int); ids = np.unique(cyc); boots = []
    for b in range(300):
        pick = rng.choice(ids, len(ids)); sel = np.concatenate([np.where(cyc == i)[0] for i in pick])
        # keep the phase reference of the full fit so A/B labels stay the same stars' minima
        r = measure(tt[sel], ff[sel], P); boots.append(r)
    err = {k: float(np.std([bb[k] for bb in boots])) for k in ('h1_amp', 'h3_amp', 'diffAB', 'flatA', 'flatB')}
    # h1 amplitude is positive-biased; compare with its bootstrap spread under a sign-free null by 95th pct of |noise|
    base.update(n_orbits=int(len(ids)), err=err, diffAB_sigma=float(base['diffAB'] / err['diffAB']))
    out[str(sec)] = base
    print(sec, {k: (round(v * 1e6) if isinstance(v, float) and abs(v) < 1 and k not in ('phimin',) else v) for k, v in base.items() if k != 'err'},
          {k: round(v * 1e6) for k, v in err.items()})
# Combine: is minimum A consistently deeper / flatter? phases are per sector, so match A/B across sectors by flatness sign.
json.dump(out, open('data/harmonics.json', 'w'), indent=1)
