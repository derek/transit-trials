"""H-0173 test, step 3: combine the cut counts (s01), list cross-match (s02) and literature look-ups into data/stars_h0173.csv
and numbers.json. 'Known eclipsing pair' as in the README plan; TESS Ten Thousand *table2* (the ~900,000-star target list)
and spectroscopic-binary catalogues do not count."""
import json, math, pandas as pd
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return round(100 * (c - h) / d, 1), round(100 * (c + h) / d, 1)
A = pd.read_csv('data/all_chance_rows.csv'); F = A[A.fails_only_updown].copy(); L = pd.read_csv('data/lists.csv')
EB_TABLES = {'J/A+A/652/A120/eb-cat': 'IJspeert+2021 OBA eclipsing-binary catalogue', 'J/ApJS/279/50/table3': 'TESS Ten Thousand vetted EB',
             'I/358/veb': 'Gaia DR3 eclipsing binaries', 'J/ApJS/258/16': 'Prsa+2022 TESS EB catalogue'}
rows = []
for _, r in F.iterrows():
    t = int(r.tic); lit = json.load(open(f'literature/{t}/literature_lookup.json')); l = L[L.tic == t].iloc[0]
    eb = [v for c in lit['catalogue_rows'] for k_, v in EB_TABLES.items() if c['table'] == k_ or c['table'].startswith(k_ + '/')]
    if isinstance(l.tess10k, str) and l.tess10k: eb.append('TESS Ten Thousand vetted EB')
    if isinstance(l.swasp, str) and l.swasp: eb.append('SuperWASP EB list')
    if l.vsx_eclipsing: eb.append('VSX eclipsing type')
    if isinstance(l.dr3_eb, str) and l.dr3_eb.startswith('DR3'): eb.append('Gaia DR3 eclipsing binaries')
    unm = sorted({s['source'] + ' ' + s['query'] for s in lit['searched'] if s['status'] != 'ok'})
    rows.append(dict(slice=int(r.slice), source=r.source, tic=t, n_ecl_3sig=int(r.n_ecl_3sig), depth_ratio=round(r.depth_ratio, 3), score_ratio=round(r.score_ratio, 3),
        passes_depth_rule=bool(r.depth), passes_score_rule=bool(r.score), known_pair=bool(eb), known_pair_from='; '.join(sorted(set(eb))),
        literature_status=lit['status'], literature_checked_utc=lit['checked_utc'], literature_not_reached='; '.join(unm),
        spectroscopic_binary_rows='; '.join(c['table'] for c in lit['catalogue_rows'] if c['table'].split('/')[0:2] in (['I', '357'], ['I', '360']) or 'SB2' in c['title'] or 'binary stars' in c['title'])))
S = pd.DataFrame(rows); S.to_csv('data/stars_h0173.csv', index=False)
N = len(A); k = int(S.known_pair.sum()); n = len(S)
num = dict(stars_in_slices_1_5=N, per_slice=A.groupby('source').size().to_dict(), fail_only_updown=n,
    known_pairs=k, known_pairs_pct=round(100 * k / n, 1), known_pairs_95=wilson(k, n),
    known_pair_tics=S[S.known_pair].tic.tolist(), pass_old=int(A.old.sum()), pass_depth_rule=int(A.depth.sum()), pass_score_rule=int(A.score.sum()),
    rescued_by_depth_rule=int(S.passes_depth_rule.sum()), rescued_known_pairs=int((S.passes_depth_rule & S.known_pair).sum()),
    flipped_pass_old=int(A.flip_old.sum()), flipped_pass_depth=int(A.flip_depth.sum()), flipped_pass_score=int(A.flip_score.sum()),
    flipped_pass_95=f'under 3/{N} ({round(300/N,1)}%)' if A.flip_depth.sum() == 0 else wilson(int(A.flip_depth.sum()), N),
    flipped_pass_tics=A[A.flip_depth].tic.tolist(), literature_unmeasured=S[S.literature_status == 'unmeasured'].tic.tolist(),
    simbad_reached=0, held_up_condition_1=k >= 3, held_up_condition_2=int(A.flip_depth.sum()) <= int(A.flip_old.sum()))
json.dump(num, open('numbers.json', 'w'), indent=1); print(json.dumps(num, indent=1)); print(S.drop(columns=['literature_not_reached']).to_string())
