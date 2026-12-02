"""Compare Gaia DR4 listings with our periods; write data/summary.csv and (with --record) verdict rows."""
import sys, os, json
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from periods import P
D = sys.argv[1]; RECORD = '--record' in sys.argv
ids = pd.read_csv(f'{D}/dr4_ids.csv', dtype=str)
tabs = {}
for t in ('vari_planetary_transit', 'vari_eclipsing_binary', 'nss_two_body_orbit'):
    tabs[t] = pd.read_csv(f'{D}/{t}.csv', dtype={'source_id': str})
tabs['vari_eclipsing_binary']['period'] = 1 / tabs['vari_eclipsing_binary'].frequency
tabs['vari_planetary_transit']['period'] = tabs['vari_planetary_transit'].transit_period
def rel(pg, ours):
    best = None
    for p in ours:
        for n in range(1, 11):
            for m in range(1, 11):
                e = abs(pg / (p * n / m) - 1)
                if best is None or (e < 0.003 and (best[3] >= 0.003 or n * m < best[1] * best[2])) or (best[3] >= 0.003 and e < best[3]):
                    best = (p, n, m, e)
    p, n, m, e = best
    if e < 0.003 and n == m == 1: return p, 'same period', e
    if e < 0.003: return p, f'{n}/{m} x our {p} d', e
    e1 = min(abs(pg / q - 1) for q in ours)
    q = min(ours, key=lambda q: abs(pg / q - 1))
    if e1 < 0.05: return q, f'close to our {q} d ({100*e1:.1f}% apart)', e1
    return None, 'different period', None
rows = []
for _, c in ids.iterrows():
    short, long_ = P[c.number]
    sid = c.dr4_source_id
    hits = []
    for t, T in tabs.items():
        for _, r in T[T.source_id == sid].iterrows():
            kind = r.solution_type if t == 'nss_two_body_orbit' else ''
            pg = float(r.period); pe = float(r.period_error) if t == 'nss_two_body_orbit' and r.period_error == r.period_error else 0.0
            q, how, e = rel(pg, short)
            if how == 'different period' and long_:      # outer orbits: no n/m ratios, compare with Gaia's error too
                ql = min(long_, key=lambda x: abs(pg / x - 1)); el = abs(pg / ql - 1)
                if el < 0.003: q, how = ql, 'same period'
                elif el < 0.05: q, how = ql, f'close to our {ql} d ({100*el:.1f}% apart)'
                elif pe and abs(pg - ql) < 2 * pe: q, how = ql, f'our {ql} d is within 2x Gaia error ({abs(pg-ql)/pe:.1f} sigma)'
            hits.append(dict(table=t, solution_type=kind, gaia_period_d=round(float(r.period), 5),
                             gaia_period_err_d=(round(float(r.period_error), 5) if t == 'nss_two_body_orbit' and r.period_error == r.period_error else
                                                (round(float(r.frequency_error) / float(r.frequency) ** 2, 6) if t == 'vari_eclipsing_binary' else None)),
                             eccentricity=(round(float(r.eccentricity), 3) if t == 'nss_two_body_orbit' and r.eccentricity == r.eccentricity else None),
                             significance=(round(float(r.significance), 1) if t == 'nss_two_body_orbit' else None),
                             relation=how, our_period_d=q))
    base = dict(number=c.number, code_name=c.code_name, star=c.id, kind=c.kind, verdict=c.verdict,
                dr3_source_id=c.dr3_source_id, dr4_source_id=sid, dr4_match=c.dr4_match)
    if not hits:
        rows.append(dict(base, table='none', relation='not listed in any of the three'))
    for h in hits:
        rows.append(dict(base, **h))
S = pd.DataFrame(rows); S.to_csv(f'{D}/summary.csv', index=False)
print(S[['number', 'code_name', 'table', 'solution_type', 'gaia_period_d', 'gaia_period_err_d', 'eccentricity', 'significance', 'relation']].to_string())
if RECORD:
    sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
    meta = json.load(open(f'{D}/meta.json'))
    run = vd.Run(sample='gaia-dr4-novelty-cases', code_version=os.environ.get('CODE_VERSION', ''),
                 threshold_version='none (info only; period relation 0.3%, n/m<=10)', source='searches/TTS-0148/README.md')
    fetched = '; '.join(f"{k} {v.get('fetched_utc')}" for k, v in meta['tables'].items())
    for _, c in ids.iterrows():
        g = S[S.number == c.number]
        if g.table.iloc[0] == 'none':
            run.add(c.id, 'novelty.gaia_dr4_lists', 'info', value=None, gaia_dr3=c.dr3_source_id,
                    reason=f'{c.code_name}: Gaia DR4 {c.dr4_source_id} ({c.dr4_match}) not in vari_planetary_transit, vari_eclipsing_binary or nss_two_body_orbit; fetched {fetched}')
        for _, h in g[g.table != 'none'].iterrows():
            run.add(c.id, 'novelty.gaia_dr4_lists', 'info', value=h.gaia_period_d, gaia_dr3=c.dr3_source_id,
                    signal_id=f"P={h.gaia_period_d}d",
                    reason=f"{c.code_name}: Gaia DR4 {c.dr4_source_id} in {h.table} {h.solution_type or ''} P={h.gaia_period_d} d: {h.relation}; fetched {fetched}")
    print('wrote', run.flush())
