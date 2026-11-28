"""Per-mode search cutoffs from the upside-down null, and known-TOI recovery at those cutoffs.

  python3 periodic_cutoffs.py NULL_TRIAGE.jsonl TOI_TRIAGE.jsonl TOIS.csv OUTDIR

Cutoff for each search mode (semi = per-season, coherent = all data) = the largest search score (SDE)
of any upside-down signal that passes every other gate (G0b known-object gates do not apply to the
null). A real signal must beat that. Null peaks below the triage floor were not vetted; if the
cutoff comes out at the floor it is conservative (the true null maximum is at or below it).
"""
import csv, json, os, sys
import numpy as np

FLOOR = 12.0


def passes_except_g0(row):
    return all(o[1] == 'pass' for o in row['outcomes'] if not o[0].startswith('G0'))


def main(null_f, toi_f, tois_f, out):
    os.makedirs(out, exist_ok=True)
    N = [json.loads(l) for l in open(null_f)]
    N = [r for r in N if 'outcomes' in r]
    cut, worst = {}, {}
    for m in ('semi', 'coherent'):
        s = [(r['peak']['sde'], r['tic'], r['vet']['P']) for r in N if r['peak']['mode'] == m and passes_except_g0(r)]
        best = max(s) if s else (FLOOR, None, None)
        cut[m] = round(max(best[0], FLOOR), 2)
        worst[m] = dict(sde=round(best[0], 2), tic=best[1], P=best[2], n_passing=len(s),
                        n_vetted=sum(1 for r in N if r['peak']['mode'] == m))
    T = [json.loads(l) for l in open(toi_f)]
    T = [r for r in T if 'outcomes' in r]
    rows = []
    for t in csv.DictReader(open(tois_f)):
        tic, P = int(t['TIC ID']), float(t['Period (days)'])
        hits = []
        for r in T:
            if r['tic'] != tic:
                continue
            for Pv in (r['vet']['P'], r['peak']['P']):
                if abs(Pv / P - 1) < 0.003:
                    hits.append(r)
                    break
        above = [h for h in hits if h['peak']['sde'] > cut[h['peak']['mode']]]
        b = max(hits, key=lambda h: h['peak']['sde'] / cut[h['peak']['mode']]) if hits else None
        rows.append(dict(toi=t['TOI'], tic=tic, period=round(P, 4), disposition=t['TFOPWG Disposition'],
                         found_any=bool(hits), recovered=bool(above),
                         best_sde=round(b['peak']['sde'], 1) if b else None, mode=b['peak']['mode'] if b else None))
    with open(os.path.join(out, 'toi_recovery.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    res = dict(cutoffs=cut, null_max_passing=worst, floor=FLOOR, n_null_stars=len({r['tic'] for r in N}),
               toi_recovered=sum(r['recovered'] for r in rows), toi_found_below_cut=sum(r['found_any'] and not r['recovered'] for r in rows),
               toi_total=len(rows))
    json.dump(res, open(os.path.join(out, 'periodic_cutoffs.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:5])
