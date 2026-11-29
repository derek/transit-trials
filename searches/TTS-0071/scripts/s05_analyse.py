"""One rule for real and upside-down runs: a star has a repeating eclipse if, after pipeline.candidate_rows (copies
dropped), it has a signal with search score above the null cutoff for its score type (data/null_cutoffs.json),
depth > 0.3%, at least 3 dips and no single dip carrying half the signal (max_ev_frac < 0.5).
(First pass used >= 2 dips; on the upside-down run that let through 6 two-dip events, so the rule was tightened
for BOTH runs before classifying: written down in the README.) The same rule is counted on the upside-down run (false-alarm count).
Then each star is put in one plain class using the catalogue checks (data/catalogues.csv). Writes
data/stars.csv and numbers.json."""
import os, sys, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import numpy as np, pandas as pd
from transit import pipeline
D = os.path.join(HERE, '..', 'data')
cuts = json.load(open(os.path.join(D, 'null_cutoffs.json')))['cuts']
S = pd.read_csv(os.path.join(D, 'sample.csv')).set_index('tic')
C = pd.read_csv(os.path.join(D, 'catalogues.csv')).set_index('tic')
MIN_DEPTH, MIN_NTR, MAX_EV = 0.003, 3, 0.5

def eclipses(rows):
    out = []
    for r in pipeline.candidate_rows(rows):
        V = r['vet']
        if (V.get('sde') or 0) > cuts.get(V.get('search_mode'), np.inf) and (V.get('depth') or 0) > MIN_DEPTH \
                and (V.get('ntr') or 0) >= MIN_NTR \
                and (V.get('max_ev_frac') if V.get('max_ev_frac') is not None else 1) < MAX_EV:
            out.append(V)
    return sorted(out, key=lambda V: -V['snr'])

def cat_periods(s):
    """(period, sep_arcsec, name) of catalogued eclipsing/variable stars from the VSX and Gaia EB strings."""
    out = []
    for part in str(s).split(' | '):
        m = re.search(r'P=([0-9.]+).*sep=([0-9]+)"', part)
        if m:
            out.append((float(m.group(1)), float(m.group(2)), part.split(' P=')[0]))
    return out

def match(P, Q, tol=0.003):
    """P matches Q at a ratio n/m with n, m <= 10."""
    return any(abs(P * m / (Q * n) - 1) < tol for n in range(1, 11) for m in range(1, 11))

real, null = {}, {}
for line in open(os.path.join(D, 'triage.jsonl')):
    d = json.loads(line)
    (null if d['invert'] else real)[d['tic']] = d['rows']
assert set(real) == set(null) == set(S.index), 'every star needs a real and an upside-down triage'
rows, n_null_stars = [], 0
for tic in S.index:
    err = [r for r in real[tic] + null[tic] if 'error' in r]
    e, en = eclipses(real[tic]), eclipses(null[tic])
    n_null_stars += bool(en)
    c = C.loc[tic]
    cats = cat_periods(c.get('vsx')) + cat_periods(c.get('gaia_eb'))
    tce = [float(x) for x in str(c.get('tce_periods')).split(';') if x not in ('', 'nan')]
    kn = [float(x) for x in str(c.get('known_periods')).split(';') if x not in ('', 'nan')]
    row = dict(tic=tic, gaia_P=S.loc[tic, 'gaia_P'], G=S.loc[tic, 'phot_g_mean_mag'], ruwe=S.loc[tic, 'ruwe'],
               M2dark=S.loc[tic, 'M2dark'], n_eclipse_signals=len(e), n_null_signals=len(en),
               unmeasured='; '.join(r['error'] for r in err)[:200])
    if e:
        V = e[0]
        row.update(P=V['P'], depth=V['depth'], dur_h=V['dur_h'], snr=V['snr'], sde=V['sde'], ntr=V['ntr'],
                   oe_sig=V.get('oe_sig_scatter'), oot_chi2=V.get('oot_chi2'), sec=V.get('sec05'), sec_e=V.get('sec05_e'),
                   gaia_over_ecl=S.loc[tic, 'gaia_P'] / V['P'])
        Ps = [W['P'] for W in e]                      # any of the star's eclipse signals may match
        on = [x for x in cats if x[1] <= 3 and any(match(P, x[0]) for P in Ps)]
        near = [x for x in cats if x[1] > 3 and any(match(P, x[0]) for P in Ps)]
        tm = [q for q in tce + kn if any(match(P, q) for P in Ps)]
        row['all_P'] = ';'.join(f'{P:.5f}' for P in Ps)
        if on:
            cls, why = 'known EB on the star', f'{on[0][2]} P={on[0][0]} d'
        elif near:
            cls, why = 'light from a known EB nearby', f'{near[0][2]} P={near[0][0]} d, {near[0][1]:.0f}" away'
        elif tm:
            cls, why = 'known to NASA (TOI/TCE)', f'TOI/TCE period {tm[0]:.5f} d'
        else:
            cls, why = 'uncatalogued repeating eclipse (lead)', ''
    else:
        onv = [x for x in cats if x[1] <= 3 and x[0] < 0.5]
        if onv:
            cls, why = 'known EB on the star', f'{onv[0][2]} P={onv[0][0]} d, below the search floor of 0.5 d'
        else:
            cls, why = 'no repeating eclipse above the null cutoff', 'dips seen by TTS-0067 are single events or sector-edge ramps'
    if err and not e:
        cls, why = 'unmeasured', row['unmeasured']
    note = []
    if e and (row.get('oot_chi2') or 0) > 100:
        note.append('light curve strongly variable outside the dips: period may be an artefact of that variability')
    if e and (row.get('oe_sig') or 0) > 3:
        note.append(f"odd and even dips differ ({row['oe_sig']:.0f} sigma): true eclipse period is probably {2 * row['P']:.5f} d")
    row.update(cls=cls, why=why, note='; '.join(note))
    rows.append(row)
out = pd.DataFrame(rows)
out.to_csv(os.path.join(D, 'stars.csv'), index=False)
num = dict(stars=len(out), null_cutoffs=cuts, rule=dict(min_depth=MIN_DEPTH, min_ntr=MIN_NTR, max_ev_frac=MAX_EV),
           real_stars_with_eclipse=int((out.n_eclipse_signals > 0).sum()),
           null_stars_with_eclipse=int(n_null_stars), classes=out.cls.value_counts().to_dict())
json.dump(num, open(os.path.join(HERE, '..', 'numbers.json'), 'w'), indent=1)
pd.set_option('display.width', 250)
print(out[['tic', 'gaia_P', 'P', 'depth', 'ntr', 'oe_sig', 'oot_chi2', 'gaia_over_ecl', 'cls', 'why', 'all_P']].to_string())
print(json.dumps(num, indent=1))
