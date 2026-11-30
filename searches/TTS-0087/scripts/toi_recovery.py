"""Known TOIs in the searched sample: was each re-found above this sample's cutoff, and would it pass every
cheap gate if it were new?  TT_TOOLS=<repo>/tools python3 toi_recovery.py run out
Match = a vetted candidate row (pipeline.candidate_rows) within 1% of the TOI period or 1/2x, 2x."""
import sys, os, json, glob
from collections import defaultdict
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mastpatch
sys.path.insert(0, os.environ['TT_TOOLS'])
from transit import known, pipeline
RUN, OUT = sys.argv[1:3]
cut = json.load(open(os.path.join(OUT, 'numbers.json')))['cutoffs']
T = defaultdict(list)
for l in open(os.path.join(RUN, 'triage.jsonl')):
    r = json.loads(l); T[r['tic']].append(r)
S = pd.read_csv('list_search.csv')
toi, ctoi, tce = known.lists()
sub = toi[toi['TIC ID'].isin(set(S.tic))]
rows = []
for _, t in sub.iterrows():
    P = t['Period (days)']
    if not (P == P and P > 0): continue
    best = None
    for r in pipeline.candidate_rows(T.get(int(t['TIC ID']), [])):
        if 'vet' not in r: continue
        if any(abs(r['vet']['P'] / (P * m) - 1) < 0.01 for m in (0.5, 1, 2)):
            if best is None or r['vet']['sde'] > best['vet']['sde']: best = r
    above = best is not None and best['vet']['sde'] > cut.get(best['vet']['search_mode'], 1e9)
    fails = [o[0] for o in best['outcomes'] if o[1] != 'pass' and not o[0].startswith('G0')] if best else []
    rows.append(dict(toi=t['TOI'], tic=int(t['TIC ID']), P=P, disp=t.get('TFOPWG Disposition'),
                     depth_ppm=t.get('Depth (ppm)'), found=best is not None, sde=None if best is None else round(best['vet']['sde'], 1),
                     above=above, gates=above and not fails, first=(fails[0] if fails else None) if best else None))
D = pd.DataFrame(rows); D.to_csv(os.path.join(OUT, 'toi_recovery.csv'), index=False)
print(D.to_string()); print('fetched', toi.attrs.get('fetched_utc'))
print('n', len(D), 'above', int(D.above.sum()), 'gates', int(D.gates.sum()))
