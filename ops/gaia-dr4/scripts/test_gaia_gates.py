"""Every gate must go red once on purpose, and empty/NaN/missing inputs must FAIL."""
import sys, copy, numpy as np
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts'); import gaia_gates as GG
C = dict(P=2.345, snr=15, n_in=8, depth=0.01, dur=0.1)
V = dict(n_ev=5, loo_min_snr=12, max_ev_frac=0.3, h1_snr=8, h2_snr=9, odd=0.01, odd_e=0.002, even=0.0102, even_e=0.002,
         sec=0.0005, sec_e=0.001, oot_chi2=1.1)
X = dict(in_dr4_pt=False, in_eb_cat=False, known_checked=True, known_periods=[], tce_checked=True, tce_periods=[5.1],
         vsx_checked=True, vsx_hit=False, ccd_n_dip=9, ccd_max_frac=0.15, color_dev_sig=0.8, rstar=0.6, dur_expected=0.09,
         nb_checked=True, nb_can_host=False, asteroid_checked=True, asteroid_hit=False, ruwe=1.0, ipd_multi=0)
T = dict(snr=9.0)
assert GG.evaluate(C, V, X, T)[0] == 'PASS', GG.evaluate(C, V, X, T)
breakers = {
 'GA0 SNR above null threshold': ('c', 'snr', 8), 'GA0 >=3 events': ('v', 'n_ev', 2), 'GA0 >=4 in-transit points': ('c', 'n_in', 3),
 'GA0b not in DR4 Gaia transit list': ('x', 'in_dr4_pt', True), 'GA0b not a catalogued EB': ('x', 'in_eb_cat', True),
 'GA0b not TOI/CTOI/known planet': ('x', 'known_periods', [4.69]), 'GA0b not SPOC TCE': ('x', 'tce_periods', [2.346]),
 'GA0b no VSX variable <5"': ('x', 'vsx_hit', True), 'GA1 leave-one-event-out': ('v', 'loo_min_snr', 5),
 'GA1 no event >50%': ('v', 'max_ev_frac', 0.6), 'GA1 both halves SNR>2': ('v', 'h2_snr', 1.5),
 'GA2 odd-even <3 sigma': ('v', 'even', 0.02), 'GA2 no secondary >3 sigma': ('v', 'sec', 0.004),
 'GA3 not a scan-law period': ('c', 'P', 0.5), 'GA3 OOT chi2<3': ('v', 'oot_chi2', 4),
 'GA3b no known asteroid at dip times': ('x', 'asteroid_hit', True), 'GA4 dip in >=7 of 9 CCDs': ('x', 'ccd_n_dip', 5), 'GA4 no CCD >40% of dip': ('x', 'ccd_max_frac', 0.6),
 'GA5 achromatic (BP,RP within 3 sigma)': ('x', 'color_dev_sig', 4), 'GA6 radius <2.2 RJ': ('c', 'depth', 0.3),
 'GA6 duration ratio 0.25-2': ('c', 'dur', 0.3), 'GA7 no blending neighbour <3"': ('x', 'nb_can_host', True),
 'GA7 RUWE<1.4': ('x', 'ruwe', 2.0), 'GA7 ipd_frac_multi_peak<10': ('x', 'ipd_multi', 30)}
n = GG.evaluate(C, V, X, T)[1]['ngates']; assert len(breakers) == n, (len(breakers), n)
for gate, (w, k, val) in breakers.items():
    c, v, x = copy.deepcopy(C), copy.deepcopy(V), copy.deepcopy(X); dict(c=c, v=v, x=x)[w][k] = val
    if gate == 'GA6 radius <2.2 RJ': x['dur_expected'] = 0.09
    got = GG.evaluate(c, v, x, T)[0]; assert got == gate, (gate, got)
# fail-closed: every single field removed or NaN must fail somewhere
for w, D in (('c', C), ('v', V), ('x', X)):
    for k in D:
        if k in ('known_periods', 'tce_periods'): continue   # empty list = nothing known: legitimately passes
        for bad in (None, np.nan, 'missing'):
            c, v, x = copy.deepcopy(C), copy.deepcopy(V), copy.deepcopy(X); dd = dict(c=c, v=v, x=x)[w]
            if bad == 'missing': dd.pop(k)
            else: dd[k] = bad
            got = GG.evaluate(c, v, x, T)[0]
            assert got != 'PASS', (w, k, bad)
assert GG.evaluate(C, V, X, {})[0] != 'PASS'          # no null threshold = fail
assert GG.evaluate({}, {}, {}, {})[0] != 'PASS'
print('all', n, 'gates go red on purpose; all missing/NaN inputs fail closed')
# every gate label has a verdicts test name, and every name is in the shared test vocabulary
assert set(GG.GATE_TESTS) == set(breakers), set(GG.GATE_TESTS) ^ set(breakers)
import pandas as _pd
_known = set(_pd.read_csv('/mnt/project-files/shared-data/verdicts/tests.csv', dtype=str).name)
_miss = [t for t in list(GG.GATE_TESTS.values()) + [GG.GA8_TEST, GG.N6_TEST] if t not in _known]
assert not _miss, _miss
# go-red: a misspelt name must be caught
assert 'gaia_lc.ga0_snr_typo' not in _known
