"""Combine each slice's v2 event table with the re-gated C10 events (s01), apply the v4 SES cutoff
(sgates.ses_cutoffs(cal, n_stars, own null after every other gate)), and recount. Writes numbers.json and
data/events_v4_<slice>.csv (every event with its v4 first failure). Fake planets: the v2 fakes were not re-measured;
fakes whose ONLY v2 failure was C10 are counted as an upper bound ("could now pass").
   python3 searches/TTS-0117/scripts/s02_analyse.py"""
import os, json, gzip, collections
import numpy as np, pandas as pd
from transit import sgates
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.abspath(os.path.join(HERE, '../..'))
CAL = sgates.load(4)
SLICES = {'TTS-0093': 'single-transit-k-dwarfs-s5', 'TTS-0094': 'single-transit-k-dwarfs-s6', 'TTS-0095': 'single-transit-k-dwarfs-s7'}


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 1.0]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 3), round(min(1, c + h), 3)]


cls = lambda d: 'long' if d >= 6 else 'short'
G = [json.loads(l) for l in gzip.open(os.path.join(HERE, 'data', 'regated.jsonl.gz'), 'rt')]
OUT = {}
for s, sample in SLICES.items():
    E = pd.read_csv(os.path.join(ROOT, 'searches', s, 'data', 'events.csv'), keep_default_na=False, na_values={'ses': ['']})
    E['pass_all_but_ses'] = E.pass_all_but_ses.astype(str) == 'True'
    E['v2_first_fail'] = E.first_fail
    E['regated'] = False
    errs = [g for g in G if g['slice'] == s and 'error' in g]
    var = []
    for g in (g for g in G if g['slice'] == s and 'error' not in g):
        kind = 'real' if g['sign'] == 1 else 'null'
        i = E.index[(E.tic == g['tic']) & (E.kind == kind) & (np.abs(E.t - g['event'][0]) < 1e-6) & (E.dur_h == g['event'][1])]
        assert len(i) == 1, (s, g['tic'])
        E.loc[i, ['first_fail', 'first_fail_outcome', 'pass_all_but_ses', 'regated']] = [g['first_fail'] or '', g['first_fail_outcome'] or '', g['pass_all_but_ses'], True]
        var.append(g['metrics'].get('var_ratio'))
    unmeas = E.index[(E.v2_first_fail == 'C10') & ~E.regated]
    E.loc[unmeas, ['first_fail', 'first_fail_outcome']] = ['unmeasured', 'unmeasured']
    E.to_csv(os.path.join(HERE, 'data', f'events_v4_{s}.csv'), index=False)
    ok = E[E.pass_all_but_ses]
    null = {c: ok[(ok.kind == 'null') & (ok.dur_h.map(cls) == c)].ses.tolist() for c in ('short', 'long')}
    n_stars = int(pd.read_csv(os.path.join(ROOT, 'searches', s, 'data', 'sample.csv')).shape[0])
    cut = sgates.ses_cutoffs(CAL, n_stars, null)
    floor = {c: sgates.ses_floor(CAL, n_stars, c) for c in ('short', 'long')}
    real_ok = ok[ok.kind == 'real'].copy(); real_ok['cut'] = real_ok.dur_h.map(cls).map(cut)
    above = real_ok[real_ok.ses > real_ok.cut]
    rescued = E[E.regated & E.pass_all_but_ses]
    still = collections.Counter(E[E.regated & ~E.pass_all_but_ses].first_fail)
    J = [json.loads(l) for l in open(os.path.join(ROOT, 'searches', s, 'data', 'inject.jsonl'))]
    J = [j for j in J if 'error' not in j]
    fk = {}
    for rp in sorted({j['rp_re'] for j in J}):
        jj = [j for j in J if j['rp_re'] == rp]
        v4_sure = sum(j.get('pass_gates', False) and j['ses'] > cut[cls(j['dur_found'])] for j in jj)
        maybe = sum(j.get('found', False) and j.get('fails') == ['C10'] and j['ses'] > cut[cls(j['dur_found'])] for j in jj)
        fk[f'{rp:g}_Re'] = dict(n=len(jj), v4_recovered_at_least=v4_sure, at_least_95=wilson(v4_sure, len(jj)),
                                failed_only_C10_above_cut=maybe, v4_recovered_at_most=v4_sure + maybe)
    v2 = json.load(open(os.path.join(ROOT, 'searches', s, 'numbers.json')))
    OUT[s] = dict(sample=sample, n_stars=n_stars, v2_cutoffs=v2['cutoffs_used'], v4_floor=floor, v4_cutoffs=cut,
                  events_c10_first_fail=dict(E[E.v2_first_fail == 'C10'].kind.value_counts()),
                  regated_events=int(E.regated.sum()), regate_errors=[(g['tic'], g['error'], g['n_events']) for g in errs],
                  var_ratio_now_below_2p5=int(sum(v is not None and v < 2.5 for v in var)),
                  var_ratio_2p5_to_5=int(sum(v is not None and 2.5 <= v < 5 for v in var)),
                  var_ratio_5_plus=int(sum(v is not None and v >= 5 for v in var)),
                  rescued_pass_all_but_ses=rescued[['tic', 'kind', 't', 'dur_h', 'depth', 'ses', 'sector', 'rp_re']].to_dict('records'),
                  regated_still_fail_first=dict(still),
                  pass_all_but_ses=dict(ok.kind.value_counts()),
                  null_survivors=null,
                  real_above_cutoff=above[['tic', 't', 'dur_h', 'depth', 'ses', 'sector', 'rp_re']].to_dict('records'),
                  best_real=(real_ok.sort_values('ses').iloc[-1][['tic', 't', 'dur_h', 'depth', 'ses', 'rp_re']].to_dict() if len(real_ok) else None),
                  fakes_v2=v2['injections'], fakes_v4=fk)
json.dump(OUT, open(os.path.join(HERE, 'numbers.json'), 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
print(json.dumps(OUT, indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x)))
