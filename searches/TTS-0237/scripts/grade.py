"""Grade the Pulse sealed set ONCE against the pre-registered bars (PREREGISTRATION.md).
Usage: python3 grade.py <sealed raw.jsonl> <answer_key.json> <out folder>
raw.jsonl comes from run_set.py run with the FROZEN cutoffs (calibration/variability_v1.yaml chance values).
Prints and writes totals; per-star lines go to <out>/per_star.csv (written after the totals are printed)."""
import csv, json, math, sys, hashlib

raw, keyf, out = sys.argv[1:4]
key = json.load(open(keyf))
R = {r['id']: r for r in map(json.loads, open(raw))}


def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'),) * 2
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (c - h), 1), round(100 * (c + h), 1)


rows = []
for i, k in key.items():
    r = R.get(i, {})
    nm = bool(r.get('not_measured')) or not r
    cs, cb = r.get('smooth', {}).get('chance'), r.get('box', {}).get('chance')
    fo = bool(r.get('found')) and not nm
    t = float(k['truth_period']) if k['truth_period'] not in ('', None) else None
    orb = r.get('orbital_period_d')
    strict = fo and t and orb and abs(orb / t - 1) <= 0.015
    lenient = fo and t and orb and any(abs(orb / (t * m) - 1) <= 0.015 for m in (0.5, 1, 2))
    rows.append(dict(id=i, group=k['group'], not_measured=nm, found=fo, kind=r.get('kind'), orbital=orb, spacing=r.get('spacing_period_d'),
                     truth=t, strict=bool(strict), lenient=bool(lenient)))
G = lambda *g: [x for x in rows if x['group'] in g and not x['not_measured']]
q, eb, ro = G('quiet'), G('detached', 'contact'), G('rotator')
b1 = sum(x['found'] for x in q); b2 = sum(x['found'] for x in eb)
b3s = sum(x['strict'] for x in eb); b3l = sum(x['lenient'] for x in eb)
b4 = sum(x['found'] and x['kind'] == 'eclipse-like' for x in ro)
nq, ne, nr = len(q), len(eb), len(ro)
bars = dict(
    B1=(b1, nq, 'at most 5% of quiet', b1 <= math.floor(0.05 * nq)),
    B2=(b2, ne, 'at least 80% of binaries found', b2 >= math.ceil(0.80 * ne)),
    B3s=(b3s, ne, 'at least 65% strict period', b3s >= math.ceil(0.65 * ne)),
    B3l=(b3l, ne, 'at least 80% lenient period', b3l >= math.ceil(0.80 * ne)),
    B4=(b4, nr, 'at most 20% of rotators eclipse-like', b4 <= math.floor(0.20 * nr)))
res = {}
for k, (a, n, s, ok) in bars.items():
    lo, hi = wilson(a, n)
    res[k] = dict(count=a, of=n, rule=s, range95_pct=[lo, hi], passed=bool(ok))
    print(f'{k}: {a}/{n}  95% range {lo}-{hi}%  bar: {s}  -> {"PASS" if ok else "FAIL"}')
print('not measured:', {g: sum(1 for x in rows if x['group'] == g and x['not_measured']) for g in ('quiet', 'detached', 'contact', 'rotator')})
print('ALL FOUR PASS' if all(v['passed'] for v in res.values()) else 'AT LEAST ONE BAR FAILED')
import os
os.makedirs(out, exist_ok=True)
json.dump(res, open(os.path.join(out, 'grade.json'), 'w'), indent=1)
with open(os.path.join(out, 'per_star.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
