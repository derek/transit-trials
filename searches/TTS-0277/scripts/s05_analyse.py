"""Cutoffs from the upside-down run, real events above them, and the fake-transit recovery. Recomputes every number
in the README from data/run/*.jsonl and writes numbers.json + data/events.csv.
   python3 searches/TTS-0277/scripts/s05_analyse.py"""
import os, json, glob, collections
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = os.path.join(HERE, 'data', 'run')
from transit import sgates
CAL = sgates.load(4)       # calibration/single_transit_gates_v4.yaml (queue file Q-0024)
FROZEN = {'short_lt6h': None, 'long_6h_plus': None}


def wilson(k, n, z=1.96):
    if n == 0:
        return [0.0, 1.0]
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(max(0, c - h), 3), round(min(1, c + h), 3)]


def cls(dur):
    return 'long_6h_plus' if dur >= 6 else 'short_lt6h'


S = pd.read_csv(os.path.join(HERE, 'data', 'sample.csv'))
R = {}
for f in sorted(glob.glob(os.path.join(RUN, 'search_*.jsonl'))):
    for l in open(f):
        r = json.loads(l); R[r['tic']] = r
searched = [r for r in R.values() if 'dip' in r]
unmeasured = [r for r in R.values() if 'dip' not in r]
G = [json.loads(l) for l in open(os.path.join(RUN, 'gated.jsonl'))]
gerr = [g for g in G if 'error' in g]
G = [g for g in G if 'error' not in g]
rows = []
for g in G:
    e = g['event']
    rows.append(dict(tic=g['tic'], kind='real' if g['sign'] == 1 else 'null', t=e[0], dur_h=e[1], depth=e[2], ses=e[3],
                     sector=e[4], rp_re=g['rp_re'], first_fail=g['first_fail'] or '', first_fail_outcome=g['first_fail_outcome'] or '',
                     pass_all_but_ses=g['pass_all_but_ses']))
E = pd.DataFrame(rows)
E.to_csv(os.path.join(HERE, 'data', 'events.csv'), index=False)
ok = E[E.pass_all_but_ses]
cut, null_max = {}, {}
nst = len(searched)
_nl = {k: ok[(ok.kind == 'null') & (ok.dur_h.map(cls) == c)].ses.tolist() for k, c in (('short', 'short_lt6h'), ('long', 'long_6h_plus'))}
_cc = sgates.ses_cutoffs(CAL, nst, _nl)
FROZEN = {'short_lt6h': float(_cc['short']), 'long_6h_plus': float(_cc['long'])}   # max(v4 floor for nst stars, own null max)
for c in FROZEN:
    nn = ok[(ok.kind == 'null') & (ok.dur_h.map(cls) == c)]
    null_max[c] = None if not len(nn) else dict(ses=round(float(nn.ses.max()), 2), tic=int(nn.loc[nn.ses.idxmax(), 'tic']),
                                                t=round(float(nn.loc[nn.ses.idxmax(), 't']), 3), dur_h=float(nn.loc[nn.ses.idxmax(), 'dur_h']))
    cut[c] = max(FROZEN[c], null_max[c]['ses'] if null_max[c] else 0)
real_ok = ok[ok.kind == 'real'].copy()
real_ok['cut'] = real_ok.dur_h.map(cls).map(cut)
above = real_ok[real_ok.ses > real_ok.cut]
ff = {k: dict(collections.Counter(E[(E.kind == k) & ~E.pass_all_but_ses].first_fail)) for k in ('real', 'null')}
inj = [json.loads(l) for l in open(os.path.join(RUN, 'inject.jsonl'))] if os.path.exists(os.path.join(RUN, 'inject.jsonl')) else []
inj = [j for j in inj if 'error' not in j]
rec = {}
for rp in sorted({j['rp_re'] for j in inj}):
    J = [j for j in inj if j['rp_re'] == rp]
    f = sum(j['found'] for j in J); pg = sum(j.get('pass_gates', False) for j in J)
    fin = sum(j.get('pass_gates', False) and j['ses'] > cut[cls(j['dur_found'])] for j in J)
    first = collections.Counter(j['fails'][0] for j in J if j.get('found') and j.get('fails'))
    rec[f'{rp:g}_Re'] = dict(n=len(J), found=f, pass_gates=pg, recovered=fin, recovered_95=wilson(fin, len(J)),
                             median_depth_ppm=round(float(np.median([j['depth'] for j in J])) * 1e6),
                             median_dur_h=round(float(np.median([j['dur_h'] for j in J])), 1), first_fail=dict(first.most_common(4)))
N = dict(stars_in_sample=len(S), stars_searched=len(searched), stars_unmeasured=len(unmeasured) + len({g['tic'] for g in gerr}),
         unmeasured_reasons=[(r['tic'], r.get('unmeasured') or r.get('error')) for r in unmeasured] + [(g['tic'], g['error']) for g in gerr],
         events_ses_gt7=dict(E.kind.value_counts()), pass_all_gates_but_ses=dict(ok.kind.value_counts()),
         null_max_after_gates=null_max, v4_floor_and_own_null_cutoffs=FROZEN, cutoffs_used=cut,
         real_above_cutoff=above[['tic', 't', 'dur_h', 'depth', 'ses', 'sector', 'rp_re']].to_dict('records'),
         best_real_passing_gates=(real_ok.sort_values('ses').iloc[-1][['tic', 't', 'dur_h', 'depth', 'ses', 'rp_re']].to_dict() if len(real_ok) else None),
         real_passing_gates_below_cut=int(len(real_ok) - len(above)),
         first_fail_counts=ff, injections=rec, n_injections=len(inj))
json.dump(N, open(os.path.join(HERE, 'numbers.json'), 'w'), indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x))
print(json.dumps(N, indent=1, default=lambda x: x.item() if hasattr(x, 'item') else str(x)))
