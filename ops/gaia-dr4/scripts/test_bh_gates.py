"""Every GB gate must go red once on purpose; every missing input must give 'unmeasured' (never pass)."""
import sys, copy, math, yaml
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts'); import bh_gates as B
# frozen numbers must match the pre-registration file
pre = yaml.safe_load(open('/mnt/project-files/discovery-gaia-dr4/blackholes/prereg_bh_v1.yaml'))['thresholds']
assert pre == B.V1, (pre, B.V1)
OK = dict(period=185.77, period_error=0.31, parallax=2.095, parallax_error=0.0175, a0=2.98, a0_error=0.22, eccentricity=0.49,
          eccentricity_error=0.02, significance=13.6, fM_lo2s=7.8, lum_star=1.0, m1_lo=0.85, rv_amplitude_robust=None,
          K_pred=81.5, rv_nb_transits=21, rv_ptp_obs=120.0, rv_ptp_pred=130.0,
          refit=dict(period=185.6, period_err=0.4, fM_lo2s=7.0, dchi2=900, shuffle_max_dchi2=60, n_shuffle=200, jackknife_min_fM_lo2s=5.5),
          nb_bright_within_2as=False, ipd_frac_multi_peak=0)
r = B.gates(OK); assert all(s == 'pass' for _, s, _ in r), r; assert B.tier(r) == 'Vetted'
def first_bad(s):
    for g, st, _ in B.gates(s):
        if st != 'pass': return g, st
breakers = {'GB0 orbit quality': [('significance', 9.0)], 'GB1 dark mass bound > 3 Msun': [('fM_lo2s', 2.9)],
            'GB2 not a Gaia artefact': [('eccentricity', 0.95)], 'GB3 light budget': [('lum_star', 400.0)],
            'GB4 speeds agree': [('rv_ptp_obs', 20.0)], 'GB6 no blending neighbour': [('ipd_frac_multi_peak', 30)]}
for g, ch in breakers.items():
    s = copy.deepcopy(OK)
    for k, v in ch: s[k] = v
    assert first_bad(s) == (g, 'fail'), (g, first_bad(s))
s = copy.deepcopy(OK); s['period'] = 366.0; s['period_error'] = 1; s['refit']['period'] = 366.0
assert ('GB2 not a Gaia artefact', 'fail') in [(g, st) for g, st, _ in B.gates(s)]
s = copy.deepcopy(OK); s['period'] = 183.0; s['refit']['period'] = 183.0   # half a year stays allowed (BH1 is 185.6 d)
assert ('GB2 not a Gaia artefact', 'pass') in [(g, st) for g, st, _ in B.gates(s)]
s = copy.deepcopy(OK); s['refit']['dchi2'] = 50; assert first_bad(s) == ('GB5 own refit holds', 'fail')
s = copy.deepcopy(OK); s['refit']['jackknife_min_fM_lo2s'] = 2.0; assert first_bad(s) == ('GB5 own refit holds', 'fail')
s = copy.deepcopy(OK); s['nb_bright_within_2as'] = True; assert first_bad(s) == ('GB6 no blending neighbour', 'fail')
s = copy.deepcopy(OK); del s['rv_ptp_obs']; s['rv_amplitude_robust'] = 10.0; assert first_bad(s) == ('GB4 speeds agree', 'fail')
# missing / NaN inputs: unmeasured, never pass
n = 0
for k in list(OK):
    for bad in (None, float('nan')):
        s = copy.deepcopy(OK); s[k] = bad
        if k in ('rv_ptp_obs', 'rv_ptp_pred'): s['rv_amplitude_robust'] = None
        res = B.gates(s)
        if k in ('rv_amplitude_robust', 'K_pred', 'rv_nb_transits'): continue   # epoch path still measured
        assert any(st == 'unmeasured' for _, st, _ in res), (k, bad, res)
        assert B.tier(res) != 'Vetted', (k, bad); n += 1
for k in OK['refit']:
    s = copy.deepcopy(OK); s['refit'][k] = None
    assert ('GB5 own refit holds', 'unmeasured') in [(g, st) for g, st, _ in B.gates(s)], k; n += 1
s = copy.deepcopy(OK); s['refit']['n_shuffle'] = 50; assert ('GB5 own refit holds', 'unmeasured') in [(g, st) for g, st, _ in B.gates(s)]
print(f'test_bh_gates: 7 gates went red on purpose (11 breaks), {n} missing-input cases all unmeasured: OK')
