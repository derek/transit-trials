"""Fresh fakes bench: new fake planets in new stars for every DIPLO release (docs/FAKES_BENCH.md, Derek, 7 Dec 2026).

In plain words: real stars with a known answer are scarce, but stars to plant a fake planet in are not. For each
release this draws stars nothing in the repository names, plants one realistic fake planet in half of them and turns
the other half upside down (dips become bumps, so any "find" is noise), and runs the same search and gates as the deep
scorecard on the release before and the release after. It reports how many fakes each finds and keeps, how many false
alarms each raises, and how many stars flipped. The stars change with every release, so nothing can be tuned to them.
It tests finding and keeping a planet-shaped dip. It cannot test telling a planet from a real impostor.

    python3 tools/fakes_bench.py draw   --label 0.12.0 --fakes 100 --upside-down 100 --out bench/
    python3 tools/fakes_bench.py run    --dir bench/ --line after --shard 0 --of 4
    python3 tools/fakes_bench.py report --dir bench/ --before before --after after      # markdown, totals only

Report only: it blocks nothing. Unmeasured is never a find, a pass or a clean star.
"""
import argparse, csv, glob, hashlib, json, math, os, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# The star rules of the monthly fresh-star scorecard (searches/TTS-0069/prereg), so the two benches read alike.
STAR_RULES = dict(spoc_ffi_sectors_min=2, null_tmag=[9, 13.5], null_teff=[3000, 7000], null_logg_min=4.0,
                  null_needs_radius_and_mass=True, null_not_toi_or_ctoi_host=True)


def seed_of(label):
    """The draw seed comes from the release label alone: nobody picks the stars, and a new label means new stars."""
    return int(hashlib.sha256(f'fakes-bench:{label}'.encode()).hexdigest()[:16], 16)


def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'), float('nan'))
    p, d = k / n, 1 + z * z / n
    c, a = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - a) / d), min(1.0, (c + a) / d))


def sign_test(b, c):
    """Exact two-sided p for b gained against c lost among the stars that flipped."""
    n, k = b + c, min(b, c)
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def pick(pool_sorted, n, seed, ok):
    """n stars from the pool in a seeded random order, keeping those `ok` accepts (the fresh scorecard's walk)."""
    import fresh_scorecard as fs
    return fs.draw_null(np.array(sorted(pool_sorted), dtype=np.int64), n, np.random.default_rng(seed), ok)


def draw(label, n_fakes, n_null, out, cache=None):
    import fresh_scorecard as fs
    import lccache as lc
    import pandas as pd
    os.makedirs(out, exist_ok=True)
    spoc, newest = fs.spoc_sector_counts(cache_dir=cache)
    used = fs.union(fs.used_tics(verdicts=None))            # every star the repository names (cases, searches, tests)
    hosts = set(lc.toi_table()['TIC ID'].astype(np.int64)) | set(
        pd.to_numeric(lc.ctoi_table()['TIC ID'], errors='coerce').dropna().astype(np.int64))
    pool = [t for t, c in spoc.items() if c >= STAR_RULES['spoc_ffi_sectors_min'] and t not in used and t not in hosts]

    def ok(chunk):
        info = lc.tic_info(chunk)
        return {int(r['_tic']) for _, r in info.iterrows() if r.get('_missing') is not True and fs.null_ok(r, STAR_RULES)}
    stars, looked = pick(pool, n_fakes + n_null, seed_of(label), ok)
    if len(stars) < n_fakes + n_null:
        sys.exit('not enough eligible stars: draw nothing (unmeasured)')
    with open(os.path.join(out, 'sample.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['role', 'tic'])
        w.writerows([['fake_host', t] for t in stars[:n_fakes]] + [['upside_down', t] for t in stars[n_fakes:]])
    info = dict(label=label, seed=seed_of(label), fakes=n_fakes, upside_down=n_null, pool=len(pool), looked_at=looked,
                spoc_target_lists=f'sectors 1-{newest}', stars_named_in_repo=len(used),
                drawn_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    json.dump(info, open(os.path.join(out, 'draw.json'), 'w'), indent=1)
    print(json.dumps(info, indent=1))


def run(d, line, shard, of, procs=4):
    """One slice of one line (a release). The fake for a star depends only on the label and the star, so both lines
    plant the same fake. A star whose data cannot be loaded is unmeasured in that line."""
    import scorecard as sc
    from transit import data
    sample = list(csv.DictReader(open(os.path.join(d, 'sample.csv'))))
    seed = json.load(open(os.path.join(d, 'draw.json')))['seed']
    mine = [s for i, s in enumerate(sample) if i % of == shard]
    jobs, keys, fakes, rows = [], [], {}, []
    for s in mine:
        tic = int(s['tic'])
        if s['role'] == 'fake_host':
            try:
                data.star(tic); data.load(tic)
                got = sc.physical_injections([tic], 1, seed=(seed + tic) % 2 ** 32)
            except Exception as e:
                rows.append(dict(role=s['role'], tic=tic, error=f'data could not be loaded: {e!r:.200}'))
                continue
            if not got:                                   # no place with three crossings: no fake, so no trial
                rows.append(dict(role=s['role'], tic=tic, not_planted=True))
                continue
            fakes[tic] = got[0][1]
            jobs.append((tic, False, fakes[tic]))
        else:
            jobs.append((tic, True, None))
        keys.append((s['role'], tic))
    for (role, tic), r in zip(keys, sc._map_resumable(jobs, procs, None)):
        row = dict(role=role, tic=tic)
        if 'error' in r:
            row['error'] = r['error']
        elif role == 'upside_down':
            row['false_alarms'] = sum(bool(x['ok']) and x.get('dup_of') is None for x in r['signals'])
        else:
            hits = [x for x in r['signals'] if sc._match(x['P'], float(fakes[tic]['P']))]
            row.update(found=bool(hits), kept=any(x['ok'] for x in hits), P=float(fakes[tic]['P']))
        rows.append(row)
    import transit
    os.makedirs(os.path.join(d, line), exist_ok=True)
    json.dump(dict(line=line, shard=shard, of=of, diplo=transit.__version__, calibration=f"periodic_gates_v{sc.current_periodic_cal()['version']}",
                   rows=rows), open(os.path.join(d, line, f'raw_{shard}.json'), 'w'), indent=1, default=float)
    print(line, 'shard', shard, 'of', of, ':', len(rows), 'stars')


def load_line(d, line):
    """{(role, tic): row} of one line, and what ran it. A star with no row (a slice that died) is unmeasured."""
    rows, meta = {}, {}
    for f in sorted(glob.glob(os.path.join(d, line, 'raw_*.json'))):
        j = json.load(open(f))
        meta = dict(diplo=j.get('diplo'), calibration=j.get('calibration'))
        for r in j['rows']:
            rows[(r['role'], int(r['tic']))] = r
    return rows, meta


def tally(sample, rows):
    t = dict(fakes=0, fakes_unmeasured=0, not_planted=0, found=0, kept=0, null=0, null_unmeasured=0, false_alarms=0,
             false_alarm_stars=0)
    for s in sample:
        r = rows.get((s['role'], int(s['tic'])))
        bad = r is None or 'error' in r
        if s['role'] == 'fake_host':
            if r is not None and r.get('not_planted'):
                t['not_planted'] += 1
                continue
            t['fakes'] += 1
            if bad:
                t['fakes_unmeasured'] += 1
                continue
            t['found'] += bool(r['found'])
            t['kept'] += bool(r['kept'])
        else:
            t['null'] += 1
            if bad:
                t['null_unmeasured'] += 1
                continue
            t['false_alarms'] += int(r['false_alarms'])
            t['false_alarm_stars'] += r['false_alarms'] > 0
    return t


def flips(sample, a, b, field):
    """(gained, lost, both measured) for a fake-host field between line a (before) and line b (after)."""
    g = l = n = 0
    for s in sample:
        if s['role'] != 'fake_host':
            continue
        x, y = a.get(('fake_host', int(s['tic']))), b.get(('fake_host', int(s['tic'])))
        if not x or not y or 'error' in x or 'error' in y or x.get('not_planted') or y.get('not_planted'):
            continue
        n += 1
        g += (not x[field]) and bool(y[field])
        l += bool(x[field]) and not y[field]
    return g, l, n


def report(d, before, after):
    sample = list(csv.DictReader(open(os.path.join(d, 'sample.csv'))))
    info = json.load(open(os.path.join(d, 'draw.json')))
    lines = [(n, *load_line(d, n)) for n in ([before] if before else []) + [after]]
    out = [f"## Fresh fakes bench: {info['label']}", '',
           f"{info['fakes']} stars with one realistic fake planet each and {info['upside_down']} stars turned upside down, "
           f"drawn for this release from {info['pool']:,} stars the repository never names. Report only.", '',
           '| Line | DIPLO | Cutoffs | Fakes found | Fakes found and kept | False alarms (upside-down stars) | Not measured |',
           '| --- | --- | --- | --- | --- | --- | --- |']
    res = dict(label=info['label'], lines={})
    for name, rows, meta in lines:
        t = tally(sample, rows)
        m = t['fakes'] - t['fakes_unmeasured']
        nm = t['null'] - t['null_unmeasured']
        rng = lambda k, n: 'not measured' if n == 0 else f'{k} of {n} ({100 * wilson(k, n)[0]:.0f}-{100 * wilson(k, n)[1]:.0f}%)'
        out.append(f"| {name} | {meta.get('diplo')} | {meta.get('calibration')} | {rng(t['found'], m)} | {rng(t['kept'], m)} | "
                   f"{'not measured' if nm == 0 else str(t['false_alarms']) + ' on ' + str(t['false_alarm_stars']) + ' of ' + str(nm) + ' stars'} | "
                   f"{t['fakes_unmeasured']} fake hosts, {t['null_unmeasured']} upside-down |")
        res['lines'][name] = dict(t, **meta)
    if before:
        a, b = lines[0][1], lines[1][1]
        out.append('')
        for field, words in (('found', 'found'), ('kept', 'found and kept')):
            g, l, n = flips(sample, a, b, field)
            out.append(f'- Fakes {words}: {g} gained, {l} lost among {n} stars measured by both (exact sign test p = {sign_test(g, l):.3f}).')
            res[f'flips_{field}'] = dict(gained=g, lost=l, both_measured=n, sign_test_p=round(sign_test(g, l), 4))
        out.append('- A difference inside the 95% ranges, or with p above 0.05, is not a change.')
    if info['fakes'] and any(v['fakes_unmeasured'] > 0.2 * v['fakes'] for v in res['lines'].values()):
        out.append('- **More than a fifth of the fake hosts were not measured in a line: treat this report as not measured.**')
    json.dump(res, open(os.path.join(d, 'report.json'), 'w'), indent=1)
    md = '\n'.join(out) + '\n'
    open(os.path.join(d, 'report.md'), 'w').write(md)
    print(md)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('draw')
    a.add_argument('--label', required=True); a.add_argument('--fakes', type=int, default=100)
    a.add_argument('--upside-down', type=int, default=100); a.add_argument('--out', required=True); a.add_argument('--cache')
    a = sub.add_parser('run')
    a.add_argument('--dir', required=True); a.add_argument('--line', required=True)
    a.add_argument('--shard', type=int, default=0); a.add_argument('--of', type=int, default=1); a.add_argument('--procs', type=int, default=4)
    a = sub.add_parser('report')
    a.add_argument('--dir', required=True); a.add_argument('--before'); a.add_argument('--after', required=True)
    o = ap.parse_args(argv)
    if o.cmd == 'draw':
        draw(o.label, o.fakes, o.upside_down, o.out, o.cache)
    elif o.cmd == 'run':
        run(o.dir, o.line, o.shard, o.of, o.procs)
    else:
        report(o.dir, o.before, o.after)


if __name__ == '__main__':
    main()
