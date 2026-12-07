"""Q-0109 analysis (rule: data/RULE_WRITTEN_FIRST_Q0109.md). Cutoffs from pipeline.null_cutoffs on this sample's upside-down
triage (as TTS-0223/scripts/analyse.py); every real signal above the cutoff goes through scripts/gaia_on_tess.py; fakes scored
against the same cutoff. Run from work/.  -> ../data/q0109_result.json, ../data/signals.csv, ../data/fakes.json"""
import sys, json, glob, numpy as np, pandas as pd
from collections import defaultdict
sys.path.insert(0, '../scripts'); import gaia_on_tess as GT
import gates
from transit import pipeline
CAL = gates.load('periodic_gates', 10)
def rows(p): return [json.loads(l) for f in sorted(glob.glob(p)) for l in open(f)]
T, TI = rows('run/triage.jsonl'), rows('run/triage_inv.jsonl')
def by(tri):
    d = defaultdict(list)
    for r in tri: d[r['tic']].append(r)
    return d
BT, BTI = by(T), by(TI)
cut, null_pass = pipeline.null_cutoffs(list(BTI.values()), CAL)
def above(r): return 'vet' in r and (r['vet'].get('sde') or 0) > cut.get(r['vet'].get('search_mode'), 1e9)
def ci(k, n, z=1.959964):
    if n == 0: return None
    p = k/n; d = 1 + z*z/n; c = (p + z*z/(2*n))/d; h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))/d; return [round(c-h, 3), round(c+h, 3)]
S = pd.read_csv('sample.csv')
# fakes (Gaia-sized and 1-4 Earth radii), scored against the same cutoff (coherent-mode cut as the bar, as TTS-0223)
bar = max(cut.values())
FG = rows('run/inject_gaia_*.jsonl'); FS = rows('run/inject_[01].jsonl')
def found(r): return bool(r.get('matched')) and (r.get('sde') or 0) > bar
gb = S.set_index('tic').G
def bins(F):
    d = defaultdict(lambda: [0, 0])
    for r in F:
        if 'error' in r: continue
        G = gb.get(r['tic']); b = '<13.0' if G < 13 else '13.0-13.5' if G < 13.5 else '13.5-14.0' if G < 14 else '14.0-14.5' if G < 14.5 else '>=14.5'
        d[b][1] += 1; d[b][0] += found(r)
    return {k: dict(found=v[0], tried=v[1], ci95=ci(*v)) for k, v in sorted(d.items())}
fg_bins = bins(FG); fs_bins = bins(FS)
def gbin(G): return '<13.0' if G < 13 else '13.0-13.5' if G < 13.5 else '13.5-14.0' if G < 14 else '14.0-14.5' if G < 14.5 else '>=14.5'
too_faint = [int(t) for t, G in gb.items() if fg_bins.get(gbin(G), {}).get('tried', 0) and fg_bins[gbin(G)]['found'] / fg_bins[gbin(G)]['tried'] < 0.25]
# real signals above the cutoff
sig = []
for tic, rs in BT.items():
    for r in pipeline.candidate_rows(rs):
        if not above(r): continue
        v = r['vet']; s = S[S.tic == tic].iloc[0]
        g = GT.check(tic, int(s.source_id), v['P'], v['t0'], v['dur_h']/24)
        ff = next((o[0] for o in r.get('outcomes', []) if o[1] != 'pass' and not o[0].startswith('G0')), None)
        g0b = any(o[0].startswith('G0b') and o[1] == 'fail' for o in r.get('outcomes', []))
        sig.append(dict(tic=int(tic), gaia=s.gaia, G=s.G, gaia_period=s.gaia_period, P_search=v['P'], sde=v['sde'], mode=v['search_mode'],
                        depth_ppm=v.get('depth_ppm'), first_fail=ff, known_list=g0b, **{k: g[k] for k in g if k not in ('tic', 'P_search')}))
        print(tic, round(v['P'], 4), round(v['sde'], 1), g.get('on_rhythm'), g.get('offsets_h'), flush=True)
D = pd.DataFrame(sig); D.to_csv('../data/signals.csv', index=False)
on = sorted(set(D.tic[D.on_rhythm == True])) if len(D) else []
meas = [t for t in S.tic if t not in too_faint or t in on]
res = dict(cutoffs=cut, bar=bar, null_signals_passing_other_gates=len(null_pass), stars=len(S), stars_with_signal_above_cut=int(D.tic.nunique()) if len(D) else 0,
           signals_above_cut=len(D), stars_on_rhythm=on, n_on=len(on), measurable=len(meas), too_faint=too_faint,
           share_on_of_measurable=round(len(on)/len(meas), 3) if meas else None, ci95=ci(len(on), len(meas)),
           fakes_gaia_depth=dict(found=sum(found(r) for r in FG), tried=sum('error' not in r for r in FG), errors=sum('error' in r for r in FG), by_G=fg_bins),
           fakes_1_4_re=dict(found=sum(found(r) for r in FS), tried=sum('error' not in r for r in FS), by_G=fs_bins))
s_ = res['share_on_of_measurable']
res['reading'] = None if s_ is None else ('rhythms often off' if s_ >= 0.25 else 'mostly noise' if s_ < 0.10 else 'inconclusive')
json.dump(res, open('../data/q0109_result.json', 'w'), indent=1, default=str); print(json.dumps(res, indent=1, default=str))
