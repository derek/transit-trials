"""Searches 5-6 gate self-test (2026-11-30, before DR4). Every W gate must go red once on purpose, every missing
input must give 'unmeasured' (never pass), and the numbers must equal the frozen plans.
Run: python3 -I test_wobble_gates.py"""
import sys, copy, yaml
import numpy as np
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts')
import wobble_gates as W
ROOT = '/mnt/project-files/discovery-gaia-dr4/'
for f, V in (('giants/prereg_gp_v1.yaml', W.V_GP), ('browndwarfs/prereg_bd_v1.yaml', W.V_BD)):
    pre = yaml.safe_load(open(ROOT + f))['thresholds']
    assert pre == V, (f, {k: (pre.get(k), V.get(k)) for k in set(pre) | set(V) if pre.get(k) != V.get(k)})


def ti(a0, i, w, O):
    i, w, O = np.radians([i, w, O])
    return (a0 * (np.cos(w) * np.cos(O) - np.sin(w) * np.sin(O) * np.cos(i)),
            a0 * (np.cos(w) * np.sin(O) + np.sin(w) * np.cos(O) * np.cos(i)),
            -a0 * (np.sin(w) * np.cos(O) + np.cos(w) * np.sin(O) * np.cos(i)),
            -a0 * (np.sin(w) * np.sin(O) - np.cos(w) * np.cos(O) * np.cos(i)))


def base(a0):
    """An M dwarf (0.4 Msun, 20 pc, BP-RP 2.6 on the single-star sequence) with a 700-day orbit of size a0 (mas)."""
    A, B, F, G = ti(a0, 60.0, 30.0, 100.0)
    s = dict(period=700.0, period_error=5.0, parallax=50.0, parallax_error=0.03, eccentricity=0.2, eccentricity_error=0.03,
             significance=25.0, a_thiele_innes=A, b_thiele_innes=B, f_thiele_innes=F, g_thiele_innes=G,
             bp_rp=2.6, MG=float(np.interp(2.6, W.ms_locus().bp_rp, W.ms_locus().mg_single)), mass_flame=np.nan,
             mass_flame_lower=np.nan, mass_flame_upper=np.nan, evolstage_flame=np.nan, sb2=False,
             rv_chisq_pvalue=0.5, rv_renormalised_gof=1.0, rv_nb_transits=20, rv_amplitude_robust=1.0,
             nb_bright_within_2as=False, ipd_frac_multi_peak=0)
    for k in 'abfg':
        s[f'{k}_thiele_innes_error'] = 0.03 * a0
    return s


def ready(s, thr):
    s = copy.deepcopy(s); s['mass'] = W.mass_posterior(s, thr)
    s['refit'] = dict(period=s['period'], period_err=5.0, fM=1e-6, dchi2=300.0, shuffle_max_dchi2=100.0, n_shuffle=200,
                      jackknife_min_fM_lo2s=5e-7, m2_med_mj=s['mass']['med'])
    return s


PL = base(0.404)          # ~3 MJ planet
BD = base(5.5)            # ~45 MJ brown dwarf
for s0, thr, want in ((PL, W.V_GP, (1, 13)), (BD, W.V_BD, (13, 80))):
    s = ready(s0, thr); s['mass']['a0_err'] = 0.03 * s['mass']['a0']
    r = W.gates(s, thr)
    assert all(x == 'pass' for _, x, _ in r), r
    assert W.tier(r) == 'Vetted', W.tier(r)
    assert want[0] <= s['mass']['med'] < want[1], s['mass']
# the other search must call each one 'Outside this search', not a verdict
s = ready(PL, W.V_BD); s['mass']['a0_err'] = 0.03 * s['mass']['a0']; assert W.tier(W.gates(s, W.V_BD)) == 'Outside this search'
s = ready(BD, W.V_GP); s['mass']['a0_err'] = 0.03 * s['mass']['a0']; assert W.tier(W.gates(s, W.V_GP)) == 'Outside this search'
print('clean planet and brown dwarf: every gate passes, Vetted; each is Outside the other search: OK')


def first_bad(s, thr):
    for g, st, _ in W.gates(s, thr):
        if st != 'pass':
            return g, st


def broke(change, thr=W.V_GP, s0=PL, after=None):
    s = copy.deepcopy(s0); s.update(change); s = ready(s, thr)
    if after:
        after(s)
    return first_bad(s, thr)


reds = {
    'W0 orbit quality': broke({'significance': 4.0}),
    'W1 mass in range': broke({}, s0=base(2.0)),                                   # ~15 MJ in the planet search
    'W1b mass precise': broke({'period_error': 400.0}),
    'W2 not a Gaia artefact': broke({'period': 362.0}),
    'W3 no hidden star': broke({'MG': PL['MG'] - 1.0}),                             # brighter than an equal pair + scatter
    'W4 speeds agree': next((g, x) for g, x, _ in W.gates(ready(dict(PL, rv_chisq_pvalue=1e-6, rv_renormalised_gof=20.0, rv_amplitude_robust=30.0), W.V_GP), W.V_GP) if g.startswith('W4')),
    'W5 no blending neighbour': broke({'nb_bright_within_2as': True}),
}
s = ready(PL, W.V_GP); s['mass']['a0_err'] = 0.03 * s['mass']['a0']; s['refit']['dchi2'] = 50.0; reds['W6 own refit holds'] = first_bad(s, W.V_GP)
for g, got in reds.items():
    assert got == (g, 'fail'), (g, got)
assert broke({'eccentricity': 0.95}) == ('W2 not a Gaia artefact', 'fail')
assert broke({'period': 2100.0}) == ('W2 not a Gaia artefact', 'fail')           # longer than DR4's 66 months
assert broke({'sb2': True}) == ('W3 no hidden star', 'fail')
assert broke({'MG': PL['MG'] - 2.0}) == ('W1 mass in range', 'unmeasured')         # far over-bright: no table mass
assert broke({'MG': PL['MG'] - 2.0, 'mass_flame': 0.45, 'mass_flame_lower': 0.42, 'mass_flame_upper': 0.48,
              'evolstage_flame': 300}) == ('W3 no hidden star', 'unmeasured')     # with a FLAME mass: light test n/a
assert broke({'MG': PL['MG'] + 3.0}) == ('W1 mass in range', 'unmeasured')        # white dwarf / subdwarf: no table mass
assert broke({'MG': PL['MG'] - 0.7}) == ('W3 no hidden star', 'unmeasured')        # M dwarf within 2x single-star scatter: can't tell
s1 = copy.deepcopy(PL); s1['bp_rp'] = 1.5; s1['MG'] = float(np.interp(1.5, W.ms_locus().bp_rp, W.ms_locus().mg_single)) - 0.7
assert broke(s1) == ('W3 no hidden star', 'fail')                                   # K dwarf: narrow sequence, 0.7 mag over = fail
assert broke({'ipd_frac_multi_peak': 30}) == ('W5 no blending neighbour', 'fail')
for k, v in (('jackknife_min_fM_lo2s', 5e-8), ('m2_med_mj', 20.0), ('period', 760.0)):
    s = ready(PL, W.V_GP); s['mass']['a0_err'] = 0.03 * s['mass']['a0']; s['refit'][k] = v
    assert first_bad(s, W.V_GP) == ('W6 own refit holds', 'fail'), k
# epoch RV path: a 30 km/s swing on a planet host fails; quiet RVs pass
s = ready(PL, W.V_GP); s['mass']['a0_err'] = 0.03 * s['mass']['a0']; s['t_periastron'] = 100.0
t = np.linspace(0, 2000, 25); err = np.full(25, 0.5)
s['rv_epoch_p'] = W.rv_epoch_p(t, 30 * np.sin(2 * np.pi * t / 300), err, s); assert dict((g, x) for g, x, _ in W.gates(s, W.V_GP))['W4 speeds agree'] == 'fail'
s['rv_epoch_p'] = W.rv_epoch_p(t, np.random.default_rng(0).normal(0, 0.5, 25), err, s); assert first_bad(s, W.V_GP) is None
# (c) twin check: M dwarf planet host with no Gaia RVs -> a star pair also fits -> W3 unmeasured, star at most Unconfirmed
s = ready(dict(PL, rv_chisq_pvalue=np.nan), W.V_GP); r = dict((g, x) for g, x, _ in W.gates(s, W.V_GP))
assert r['W4 speeds agree'] == 'unmeasured' and r['W3 no hidden star'] == 'unmeasured', r
assert W.stellar_alternative(s, W.V_GP)[0] is True
# a Sun-like host (narrow sequence) with a 40 MJ companion and no RVs: no star pair fits -> W3 passes
sun = base(1.0); sun.update(bp_rp=0.85, MG=float(np.interp(0.85, W.ms_locus().bp_rp, W.ms_locus().mg_single)), parallax=20.0,
                            rv_chisq_pvalue=np.nan)
A, B, F, G = ti(1.9, 60.0, 30.0, 100.0); sun.update(a_thiele_innes=A, b_thiele_innes=B, f_thiele_innes=F, g_thiele_innes=G)
s = ready(sun, W.V_BD); r = dict((g, x) for g, x, _ in W.gates(s, W.V_BD))
assert 13 <= s['mass']['med'] < 80 and r['W3 no hidden star'] == 'pass' and W.stellar_alternative(s, W.V_BD)[0] is False, (s['mass']['med'], r)
print('every gate W0-W6 went red on purpose (plus e, long period, SB2, ipd, 3 refit parts, epoch RVs): OK')

n = 0
for k in ('period', 'parallax', 'parallax_error', 'eccentricity', 'significance', 'a_thiele_innes', 'bp_rp', 'MG', 'sb2', 'rv_chisq_pvalue', 'rv_nb_transits', 'nb_bright_within_2as',
          'ipd_frac_multi_peak'):
    for bad in (None, float('nan')):
        s = copy.deepcopy(PL); s[k] = bad
        s = ready(s, W.V_GP)
        if np.isfinite(W._n(s['mass'].get('a0'))):
            s['mass']['a0_err'] = 0.03 * s['mass']['a0']
        res = W.gates(s, W.V_GP)
        assert any(x == 'unmeasured' for _, x, _ in res), (k, bad, res)
        assert W.tier(res) not in ('Vetted',), (k, bad, W.tier(res)); n += 1
for k in ('period', 'period_err', 'fM', 'dchi2', 'shuffle_max_dchi2', 'jackknife_min_fM_lo2s', 'm2_med_mj', 'n_shuffle'):
    s = ready(PL, W.V_GP); s['mass']['a0_err'] = 0.03 * s['mass']['a0']; s['refit'][k] = None
    assert ('W6 own refit holds', 'unmeasured') in [(g, x) for g, x, _ in W.gates(s, W.V_GP)], k; n += 1
s = ready(PL, W.V_GP); s['mass']['a0_err'] = 0.03 * s['mass']['a0']; s['refit']['n_shuffle'] = 50
assert ('W6 own refit holds', 'unmeasured') in [(g, x) for g, x, _ in W.gates(s, W.V_GP)]
s = copy.deepcopy(PL); s['MG'] = 20.0; s = ready(s, W.V_GP)          # no host mass (outside the table, no FLAME)
assert ('W1 mass in range', 'unmeasured') in [(g, x) for g, x, _ in W.gates(s, W.V_GP)]
print(f'{n + 2} missing-input cases: all unmeasured, none Vetted: OK')
print('test_wobble_gates: OK')
