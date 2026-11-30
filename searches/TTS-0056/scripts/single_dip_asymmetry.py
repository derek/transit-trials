"""Do one-off dips outnumber one-off bumps after every gate? (METHOD_AUDIT finding 5)

The upside-down null only imitates noise that makes dips and bumps alike. If effects that make dips but never
bumps (scattered light, pointing jumps, a neighbour's eclipse) got through the gates often, the real search would
keep clearly more one-off dips than the upside-down search keeps bumps. This counts both, from the single-dip
search of 12,820 stars (cases/TTC-0012/data/triage_A1.csv: every event with score 12 or more that passed the
automatic gates, both directions, with the asteroid gate). An event whose asteroid gate is not FAIL counts as kept
(unmeasured counts as kept, as in the search). Stars are counted, not events, because one star can repeat.
It is a count from an existing run, not a new null: it can show a large excess of dips, not rule out a small one.
A second count (added 29 Nov) looks for dip-only effects shared between stars, the kind a camera-wide artefact
makes: for every event before any gate (cases/TTC-0012/data/events.jsonl.gz, score above 7), is there another
star on the same sector and camera with an event of the same direction within 0.2 days? The share is compared
with what the camera's own event rate gives by chance, for dips and for bumps. If dips coincided across stars
clearly more than bumps do, the upside-down null would be missing a shared dip-only effect.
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
    out['shared_across_stars'] = shared()
    json.dump(out, open(os.path.join(HERE, '..', 'data', 'single_dip_asymmetry.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


def shared(window=0.2, span=27.0):
    import gzip, collections
    import numpy as np
    ev = {'dip': collections.defaultdict(list), 'inv': collections.defaultdict(list)}
    for line in gzip.open(os.path.join(ROOT, 'cases', 'TTC-0012', 'data', 'events.jsonl.gz'), 'rt'):
        r = json.loads(line); cam = r.get('cam', {})
        for k in ev:
            for e in r[k]:
                sec = str(int(e[4]))
                if sec in cam and e[3] > 7:
                    ev[k][(sec, cam[sec])].append((e[0], int(r['tic']), e[3]))
    out = dict(source='cases/TTC-0012/data/events.jsonl.gz', window_days=window, rows=[])
    for thr in (7, 12, 20):
        row = dict(score_at_least=thr)
        for k, name in (('dip', 'dips'), ('inv', 'bumps')):
            tot = co = 0; exp = 0.0
            for L in ev[k].values():
                t = np.array([x[0] for x in L]); ids = np.array([x[1] for x in L]); ses = np.array([x[2] for x in L])
                lam = len(t) / span * 2 * window
                for i in np.where(ses >= thr)[0]:
                    tot += 1; co += bool(((np.abs(t - t[i]) < window) & (ids != ids[i])).any()); exp += 1 - np.exp(-lam)
            row[name] = dict(events=tot, with_another_star=co, share=round(co / tot, 3), by_chance=round(exp / tot, 3),
                             excess_points=round(100 * (co - exp) / tot, 1))
        out['rows'].append(row)
    return out


if __name__ == '__main__':
    main()
