"""How many tries has the project had? (docs/METHOD_AUDIT.md finding 6)

In plain words: every search sets its own cutoff for its own stars, but chances add up. Search enough stars in
enough ways and noise alone will clear a cutoff somewhere. This script counts, from the shared verdicts table,
how many stars each search has looked at and how many upside-down (null) stars back its cutoff, and writes
docs/TRIES.md. A survivor's report should quote the line for its search: "expected noise signals this strong
across everything searched so far".

    python3 tools/tries.py            # prints the table
    python3 tools/tries.py --write    # also rewrites docs/TRIES.md

The bound used: if a null of N stars lets nothing through every gate, the false-alarm rate per star is below
3/N at 95% confidence (the "rule of three"), so M real stars are expected to give fewer than 3*M/N noise
survivors. With k > 0 null survivors the estimate is k*M/N.
"""
import argparse, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SHARED = '/mnt/project-files/shared-data'


def table():
    sys.path.insert(0, SHARED if os.path.isdir(SHARED) else HERE)
    import verdicts as vd
    return vd.table()


def expected_noise(n_real, n_null, null_survivors=0):
    """(estimate or None, 95% upper bound) of noise signals passing every gate among n_real stars."""
    if not n_null:
        return None, None
    if null_survivors:
        return null_survivors * n_real / n_null, None
    return None, 3.0 * n_real / n_null


def summarise(df):
    """One row per search sample: real stars, null stars, survivors on real data."""
    df = df[df['superseded'].fillna('') == '']
    rows = []
    for sample, d in df.groupby('sample'):
        real = d[d['data_kind'] == 'real']; inv = d[d['data_kind'] == 'inverted']
        if not len(real):
            continue
        v = real[real['test'] == 'verdict']
        rows.append(dict(sample=sample, first=str(real['date'].min()), stars=int(real['star_id'].nunique()),
                         null_stars=int(inv['star_id'].nunique()),
                         null_verdict_pass=int(((inv['test'] == 'verdict') & (inv['outcome'] == 'pass')).sum()),
                         survivors=int(v[v['outcome'] == 'pass']['star_id'].nunique()),
                         cutoffs=', '.join(sorted({str(x) for x in real['threshold_version'].dropna().unique()}))[:90]))
    return sorted(rows, key=lambda r: (r['first'], r['sample']))


def markdown(rows, when):
    tot = sum(r['stars'] for r in rows)
    s = ['# How many tries the project has had', '',
         f'Written by `python3 tools/tries.py --write` from the shared verdicts table on {when}. Do not edit by hand.', '',
         'Every search sets its own cutoff, but chances add up: search enough stars in enough ways and noise alone clears a '
         'cutoff somewhere. This page counts the tries. The last column is the number of noise-only signals expected to pass '
         "every gate in that search, judged from its own upside-down (null) run: an estimate when the null let something "
         'through, otherwise an upper limit ("under"), which is large when the null was small. A blank means the search '
         'recorded no null in the table.', '',
         f'**{len(rows)} searches, {tot:,} star-searches in total** (a star searched by two methods counts twice).', '',
         '| Search | First run | Stars | Null stars | Survivors on real data | Expected noise survivors |', '| --- | --- | --- | --- | --- | --- |']
    for r in rows:
        est, ub = expected_noise(r['stars'], r['null_stars'], r['null_verdict_pass'])
        e = f'about {est:.1f}' if est is not None else (f'under {ub:.1f}' if ub is not None else '')
        s.append(f"| `{r['sample']}` | {r['first']} | {r['stars']:,} | {r['null_stars']:,} | {r['survivors']} | {e} |")
    s += ['', 'How to read it: a search with 1 survivor and "under 3" expected noise survivors has not shown, from its score alone, '
          'that the survivor is real. That is what the held-out check (`holdout.split_half`) and new data are for. '
          'Survivors of re-checks of known candidates (TOI re-vets, external claims) are not noise tries in this sense: '
          'the signal was given, not searched for.', '']
    return '\n'.join(s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--write', action='store_true')
    a = ap.parse_args(argv)
    md = markdown(summarise(table()), time.strftime('%Y-%m-%d', time.gmtime()))
    print(md)
    if a.write:
        open(os.path.join(ROOT, 'docs', 'TRIES.md'), 'w').write(md)


if __name__ == '__main__':
    main()
