"""Do one-off dips outnumber one-off bumps after every gate? (METHOD_AUDIT finding 5)

The upside-down null only imitates noise that makes dips and bumps alike. If effects that make dips but never
bumps (scattered light, pointing jumps, a neighbour's eclipse) got through the gates often, the real search would
keep clearly more one-off dips than the upside-down search keeps bumps. This counts both, from the single-dip
search of 12,820 stars (cases/TTC-0012/data/triage_A1.csv: every event with score 12 or more that passed the
automatic gates, both directions, with the asteroid gate). An event whose asteroid gate is not FAIL counts as kept
(unmeasured counts as kept, as in the search). Stars are counted, not events, because one star can repeat.
It is a count from an existing run, not a new null: it can show a large excess of dips, not rule out a small one.
   python3 scripts/single_dip_asymmetry.py   -> data/single_dip_asymmetry.json"""
import json, os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SRC = os.path.join(ROOT, 'cases', 'TTC-0012', 'data', 'triage_A1.csv')


def main():
    d = pd.read_csv(SRC); kept = d[d.A1 != 'FAIL']
    out = dict(source='cases/TTC-0012/data/triage_A1.csv', stars_searched=12820, thresholds={})
    for thr in (12, 15, 20, 25):
        row = {}
        for run, name in (('dip', 'dips'), ('inv', 'bumps')):
            g = kept[(kept.run == run) & (kept.ses >= thr)]
            row[name] = dict(events=int(len(g)), stars=int(g.tic.nunique()), tics=sorted(int(x) for x in g.tic.unique()))
        out['thresholds'][str(thr)] = row
    top = kept.sort_values('ses', ascending=False).head(6)
    out['strongest_kept'] = [dict(tic=int(r.tic), direction='dip' if r.run == 'dip' else 'bump', score=round(float(r.ses), 2),
                                  depth_ppm=round(float(r.depth) * 1e6), hours=float(r.dur_h)) for r in top.itertuples()]
    json.dump(out, open(os.path.join(HERE, '..', 'data', 'single_dip_asymmetry.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
