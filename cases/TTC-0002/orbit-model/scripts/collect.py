"""Copy the small results of the fits from the scratch folder into ../data/ (one file per test), then write
../data/headline.json: every number quoted on the case page, recomputed here from those files."""
from common import *
import glob
W = WORK; J = lambda f: json.load(open(f))
def slim(o, keep): return {k: o[k] for k in keep if k in o}
# fits from the timing search (step 3), restarts (multistart, polish) and the counter-rotating version
fits = []
for f in sorted(glob.glob(W+'/fit3_*.json'))+sorted(glob.glob(W+'/multistart_[0-9]*.json'))+sorted(glob.glob(W+'/polish_*.json')):
    o = J(f); p = o['p']; fits.append(dict(file=os.path.basename(f), chi2=o['chi2'], mutual=mutual(p), m3=p['m3'], P2=p['P2'], i2=p['i2'], m1=p['m1'], m2=p['m2'], l3=p['l3']))
json.dump(dict(made_by='cases/TTC-0002/orbit-model/scripts/collect.py (from fit3.py, multistart.py, polish.py)', fits=fits), open(os.path.join(DATA, 'restarts.json'), 'w'), indent=1)
l3 = [slim(J(f), ['tag', 'chi2', 'chi2_prior_nolight', 'l3', 'l3_ms', 'mutual']) | {k: J(f)['p'][k] for k in ('m3', 'P2', 'm1', 'm2', 'i1', 'R1', 'R2')} for f in sorted(glob.glob(W+'/fit_l3_*.json'))]
json.dump(dict(made_by='cases/TTC-0002/orbit-model/scripts/fit_l3.py', fits=l3), open(os.path.join(DATA, 'third_light_fits.json'), 'w'), indent=1)
sens = [slim(J(f), ['mode', 'seed', 'windows', 'limb_darkening', 'chi2_start', 'chi2', 'chi2_prior', 'mutual', 'e2', 'measured', 'moved_from_start', 'diff_from_best_fit', 'end']) for f in sorted(glob.glob(W+'/sens_*_*.json'))]
json.dump(dict(made_by='cases/TTC-0002/orbit-model/scripts/sens_moved.py', runs=sens), open(os.path.join(DATA, 'sensitivity_moved.json'), 'w'), indent=1)
best = J(BEST); E = J(os.path.join(DATA, 'best_fit_errors.json')); H = J(os.path.join(DATA, 'holdout.json')); B = J(os.path.join(DATA, 'brightness_check.json'))
T = J(os.path.join(DATA, 'timing_split.json')); PU = J(os.path.join(DATA, 'pulsation.json'))
ps = os.path.join(DATA, 'posterior_summary.json'); PS = J(ps)['percentiles_2p5_16_50_84_97p5'] if os.path.exists(ps) else None
retro = [f for f in fits if f['mutual'] > 90 and f['file'].startswith('polish_retro')]
bestchi = E['chi2']
sv = [s for s in sens]
rng_ = lambda k: [min(s['end'][k] for s in sv), max(s['end'][k] for s in sv)]
head = dict(made_by='cases/TTC-0002/orbit-model/scripts/collect.py',
    main_fit=dict(chi2=bestchi, n_points=E['n_points'], reduced_chi2=E['reduced_chi2'], values=E['values'], errors=E['errors_scaled'], derived=E['derived']),
    posterior=PS,
    counter_rotating=dict(best_chi2=min(f['chi2'] for f in retro) if retro else None, worse_by=(min(f['chi2'] for f in retro)-bestchi) if retro else None),
    restarts=dict(n=len(fits), n_within_50_of_best=sum(f['chi2'] < bestchi+50 for f in fits), next_best_other_answer=min([f['chi2'] for f in fits if f['chi2'] > bestchi+50 and f['mutual'] < 90], default=None)),
    third_light={f['tag']: f['chi2'] for f in l3} | dict(ms_star_share=B['ms_star_share_TESS_for_fitted_m3'], brightness_extra_light_share_G=[r['third_light_share_G'] for r in B['rows']]),
    holdout=dict(test_windows=H['n_test_windows'], rms_min=H['forecast']['timing']['rms_min'], max_abs_min=H['forecast']['timing']['max_abs_min'],
                 two_star_rms_min=H['two_star']['timing']['rms_min'], test_chi2_per_point=H['forecast']['test_chi2_per_point'], mutual=H['forecast']['mutual_deg']),
    sensitivity=dict(n=len(sv), all_moved=all(s['measured'] for s in sv), m3_range=rng_('m3'), P2_range=rng_('P2'), m1_range=rng_('m1'), m2_range=rng_('m2'),
                     mutual_range=[min(s['mutual'] for s in sv), max(s['mutual'] for s in sv)], e2_range=[min(s['e2'] for s in sv), max(s['e2'] for s in sv)]),
    timing=T, pulsation=dict(near_8p59_ppm=PU['near_8p59_max']['amp_ppm'], noise_median_ppm=PU['median_amplitude_ppm'], at_twice_orbit_ppm=PU['near_0p50_before']['amp_ppm'],
                              strongest_cd_ppm=PU['all_sectors_top_peaks_cd_ppm'][0]))
json.dump(head, open(os.path.join(DATA, 'headline.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in head.items() if k not in ('main_fit', 'posterior', 'timing')}, indent=1))
