"""TTS-0218: found fraction of the planted fakes (inject_run.py, seed 2218), against the sample's upside-down cutoff and,
for comparison only, the frozen periodic_gates_v10 cutoff. Wilson 95% ranges.  python3 scripts/fakes.py -> data/fakes.json"""
import glob, json, math
def wilson(k, n, z=1.96):
    if n == 0: return (0, 1)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - h) / d, 3), round((c + h) / d, 3))
N = json.load(open('data/numbers.json')); cut, frozen = N['cutoffs'], N['frozen']
R = [json.loads(l) for f in sorted(glob.glob('work/run/inject_*.jsonl')) for l in open(f)]
ok = [r for r in R if 'error' not in r]
def found(r, c): return r.get('matched') and r['sde'] > c.get(r['mode'], 1e9)
out = dict(planted=len(R), errors=len(R) - len(ok), matched=sum(bool(r.get('matched')) for r in ok))
for name, c in (('sample_cutoff', cut), ('frozen_cutoff', frozen)):
    f = [r for r in ok if found(r, c)]; p = [r for r in f if r.get('gates_pass')]
    out[name] = dict(cut=c, found=len(f), found_95=wilson(len(f), len(ok)), passed=len(p), passed_95=wilson(len(p), len(ok)),
                     first_fail_of_found={k: sum(r.get('first_fail') == k for r in f) for k in {r.get('first_fail') for r in f}})
big = [r for r in ok if r['rp'] >= 2]
out['rp_ge_2'] = dict(n=len(big), found_frozen=sum(found(r, frozen) for r in big), found_sample=sum(found(r, cut) for r in big))
json.dump(out, open('data/fakes.json', 'w'), indent=1, default=str); print(json.dumps(out, indent=1, default=str))
