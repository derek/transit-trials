"""Hunch H-0182 test for Jitter (TIC 167208380): does Gaia DR4's tilt miss the eclipse-timing tilt by more than the fit's
resampling error, while period and loop size agree?

argv: npz (CCD errors only, from s01_load.py) out.json
 - free fit from scratch (bh_gb5.fit_orbit, 20 random starts);
 - 300 fresh pass bootstraps (seeds 3000-3299, not TTS-0183's 1000-1149), refit from scratch each time;
 - the timing model's 2000 posterior samples (cases/TTC-0004/orbit-model/data/posterior_samples_thinned.csv) and its
   sensitivity variants (variant_forecasts.csv);
 - difference fit - model by random pairing (20,000 pairs).
Operational reading of HELD UP IF, fixed before the numbers were computed: period and loop agree = the two 95% ranges
overlap; tilt misses = the 95% range of (fit tilt - model tilt) excludes zero."""
import sys, json, csv, numpy as np
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts'); sys.path.insert(0, '/home/user/transit-trials/searches/TTS-0219/scripts')
import bh_gb5 as G
from common import elements
from multiprocessing import Pool
C = '/home/user/transit-trials/cases/TTC-0004/orbit-model/data/'
d = dict(np.load(sys.argv[1])); n = len(d['t'])


def one(seed):
    r = np.random.default_rng(seed); idx = np.sort(r.integers(0, n, n))
    try:
        f = G.fit_orbit({k: v[idx] for k, v in d.items()}, n_starts=6, seed=seed)
    except Exception:
        return None
    el = elements(f['A'], f['B'], f['F'], f['G'])
    return [f['period'], f['e'], el[0], el[1], f['chi2']]


if __name__ == '__main__':
    real = G.fit_orbit(d, n_starts=20, seed=1)
    rel = elements(real['A'], real['B'], real['F'], real['G'])
    with Pool(4) as p:
        B = np.array([b for b in p.map(one, range(3000, 3300)) if b])
    pct = lambda x: [float(np.percentile(x, q)) for q in (2.5, 16, 50, 84, 97.5)]
    post = list(csv.DictReader(open(C + 'posterior_samples_thinned.csv')))
    mi = np.array([float(r['i2']) for r in post]); mP = np.array([float(r['P2']) for r in post])
    var = {r['test']: float(r['i2']) for r in csv.DictReader(open(C + 'variant_forecasts.csv'))}
    # model loop range taken from TTS-0183's results.json (3-8% third light), not recomputed here
    m83 = json.load(open('/home/user/transit-trials/searches/TTS-0183/data/results.json'))['model']
    rng = np.random.default_rng(7); N = 20000
    fi = B[rng.integers(0, len(B), N), 3]; mm = mi[rng.integers(0, len(mi), N)]
    diff = fi - mm
    # same difference against each sensitivity variant (fit spread only; the variant is one number)
    vdiff = {k: [float(np.percentile(B[:, 3] - v, q)) for q in (2.5, 50, 97.5)] for k, v in var.items()}
    fit_sig = (np.percentile(B[:, 3], 84) - np.percentile(B[:, 3], 16)) / 2
    mod_sig = (np.percentile(mi, 84) - np.percentile(mi, 16)) / 2
    out = dict(n_pass=n, dof=n - 12, real=dict(P=real['period'], e=real['e'], a0=rel[0], incl=rel[1], chi2=real['chi2']),
               boot_n=int(len(B)), boot_P=pct(B[:, 0]), boot_e=pct(B[:, 1]), boot_a0=pct(B[:, 2]), boot_incl=pct(B[:, 3]),
               model_P=pct(mP), model_incl=pct(mi), model_loop_95=[m83['loop_with_3_to_8pct_light'][0], m83['loop_with_3_to_8pct_light'][2]],
               diff_incl=pct(diff), frac_diff_le_0=float(np.mean(diff <= 0)),
               fit_sigma_incl=float(fit_sig), model_sigma_incl=float(mod_sig),
               diff_over_combined_sigma=float((np.median(B[:, 3]) - np.median(mi)) / np.hypot(fit_sig, mod_sig)),
               diff_vs_variants=vdiff,
               P_ranges_overlap=bool(np.percentile(B[:, 0], 97.5) >= np.percentile(mP, 2.5) and np.percentile(B[:, 0], 2.5) <= np.percentile(mP, 97.5)),
               loop_ranges_overlap=bool(np.percentile(B[:, 2], 97.5) >= m83['loop_with_3_to_8pct_light'][0] and np.percentile(B[:, 2], 2.5) <= m83['loop_with_3_to_8pct_light'][2]),
               tilt_diff_95_excludes_zero=bool(np.percentile(diff, 2.5) > 0 or np.percentile(diff, 97.5) < 0),
               model_median_outside_fit_95=bool(np.median(mi) < np.percentile(B[:, 3], 2.5) or np.median(mi) > np.percentile(B[:, 3], 97.5)))
    json.dump(out, open(sys.argv[2], 'w'), indent=1); print(json.dumps(out, indent=1))
