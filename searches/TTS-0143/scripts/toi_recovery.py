"""Was each known TOI on a slice star found above the cutoff (period within 1%, or 1/2, 2x)?
  python3 toi_recovery.py RUN_DIR OUT_CSV"""
import sys, json, glob, pandas as pd
RUN, OUT = sys.argv[1:3]
CUT = {'semi': 12.0, 'coherent': 14.86}
S = {r['tic']: r for f in glob.glob(f'{RUN}/search_[0-9]*.jsonl') for r in map(json.loads, open(f))}
T = pd.read_csv('toi_in_sample.csv')
rows = []
for _, t in T.iterrows():
    r = S.get(int(t['TIC ID']), {}); P = t['Period (days)']
    m = [p for p in r.get('peaks', []) if any(abs(p['P'] / (P * f) - 1) < 0.01 for f in (0.5, 1, 2))]
    best = max((p['sde'] for p in m), default=None)
    rows.append(dict(toi=t['TOI'], tic=int(t['TIC ID']), P=P, disp=t['TFOPWG Disposition'],
                     in_range=P <= 1.0, found=bool(m) and any(p['sde'] > CUT[p['mode']] for p in m), best_sde=best))
pd.DataFrame(rows).to_csv(OUT, index=False); print(pd.DataFrame(rows).to_string())
