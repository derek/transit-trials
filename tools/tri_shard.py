"""Split one star's TRICERATOPS repeats over several CI machines, then put the answers back together (7 Dec 2026).

Why: the repeats are independent random draws, DIPLO runs them 20 at a time, and on a GitHub runner
side-by-side repeats lose the machine (TT runs 47830660341 and 47832392552) while one-at-a-time takes over 5.7 hours
(run 47770024269). Four machines doing 5 repeats each, one at a time, finish in about 1.5 hours with the same science:
the same 20 draws of the same calculation on the same inputs. No cutoff changes.

    TRI_SHARD=2/4  (this machine does repeats for part 2 of 4)   -> apply(dcal) sets n_runs (and raw_runs) to the share
    combine(paths) -> one result: the 20 judged repeats' mean and range, exactly as DIPLO's own summary words it.

A part that is not measured (an outage, a degenerate answer) makes the whole star not measured: never a pass.
"""
import math
import os


def parts_from_env(env=None):
    """(index, count) from TRI_SHARD='i/n', or None when the star is not split."""
    v = (env if env is not None else os.environ).get('TRI_SHARD', '').strip()
    if not v:
        return None
    i, n = (int(x) for x in v.split('/'))
    if not (n >= 1 and 0 <= i < n):
        raise ValueError(f'TRI_SHARD must be i/n with 0 <= i < n, not {v!r}')
    return i, n


def apply(dcal, env=None):
    """Give this machine its share of the repeats (in place). Returns (i, n) or None. Every part does at least one."""
    sh = parts_from_env(env)
    if sh is None:
        return None
    _, n = sh
    t = dcal['triceratops']
    t['n_runs'] = max(1, math.ceil(int(t['n_runs']) / n))
    d = t.get('drop_pixel_excluded')
    if d and d.get('raw_runs'):
        d['raw_runs'] = max(1, math.ceil(int(d['raw_runs']) / n))
    return sh


def _tri(out):
    return next((c for c in out.get('checks', []) if c.get('test') == 'fpp.triceratops'), None)


def combine(outs, validate_below=0.015, nfpp_below=0.001, expect=None):
    """outs: the parts' result dicts (what triceratops_one.py writes). Returns a dict: outcome, FPP, NFPP, ranges,
    the runs, a plain sentence. `measured` False when any part is not measured. `expect`: how many parts there should be;
    fewer (a machine was lost) gives `complete` False, the numbers of the parts that arrived, and never a pass."""
    if not outs:
        return dict(measured=False, why='no parts')
    runs, raw, why_bad = [], [], []
    for k, o in enumerate(outs):
        c = _tri(o)
        if c is None:
            why_bad.append(f'part {k}: no TRICERATOPS check')
            continue
        if c.get('outcome') not in ('pass', 'info'):
            why_bad.append(f'part {k}: {c.get("outcome")}: {str(c.get("reason"))[:200]}')
            continue
        ex = c.get('extra') or {}
        runs += [tuple(r) for r in ex.get('runs') or []]
        raw += [tuple(r) for r in (ex.get('pixel_exclusion') or {}).get('raw_runs') or []]
    if why_bad or not runs:
        return dict(measured=False, why='; '.join(why_bad) or 'no repeats', parts=len(outs))
    import numpy as np
    a = np.array(runs, float)
    if not np.all(np.isfinite(a)):
        return dict(measured=False, why='FPP or NFPP not finite', parts=len(outs))
    fpp, nfpp = float(a[:, 0].mean()), float(a[:, 1].mean())
    complete = expect is None or len(outs) >= int(expect)
    strong = complete and fpp < validate_below and nfpp < nfpp_below
    res = dict(measured=True, complete=complete, parts=len(outs), n_runs=len(a), FPP=fpp, NFPP=nfpp,
               FPP_range=[float(a[:, 0].min()), float(a[:, 0].max())],
               NFPP_range=[float(a[:, 1].min()), float(a[:, 1].max())],
               FPP_sd=float(a[:, 0].std(ddof=1)) if len(a) > 1 else None,
               reaches_strong_candidate_bar=bool(strong), runs=[list(map(float, r)) for r in runs],
               raw_runs=[list(map(float, r)) for r in raw])
    if raw:
        r = np.array(raw, float)
        res['raw_FPP'], res['raw_NFPP'] = float(r[:, 0].mean()), float(r[:, 1].mean())
    res['why'] = (('' if complete else f'PARTIAL, {len(outs)} of {expect} machines delivered (never a pass): ') +
                  f'mean of {len(a)} runs from {len(outs)} machines: FPP {fpp:.3g} (range {a[:, 0].min():.3g} to '
                  f'{a[:, 0].max():.3g}), NFPP {nfpp:.2g} (range {a[:, 1].min():.2g} to {a[:, 1].max():.2g}); '
                  f'assumes the dip is real and a typical target')
    return res


def main(argv=None):
    """python tools/tri_shard.py combine OUTFILE EXPECTED_PARTS PART.json [PART.json ...]  (prints the sentence; exit 1 if not measured or partial)"""
    import json
    import sys
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) < 4 or a[0] != 'combine':
        print(main.__doc__)
        return 2
    outs = [json.load(open(p)) for p in a[3:]]
    res = combine(outs, expect=int(a[2]))
    res['parts_files'] = [os.path.basename(p) for p in a[3:]]
    json.dump(res, open(a[1], 'w'), indent=1)
    line = ('NOT MEASURED: ' if not res['measured'] else '') + res['why']
    print(line)
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        open(os.environ['GITHUB_STEP_SUMMARY'], 'a').write(f'**{os.path.basename(a[1])}**: {line}\n\n')
    return 0 if res['measured'] and res.get('complete', True) else 1


if __name__ == '__main__':
    raise SystemExit(main())
