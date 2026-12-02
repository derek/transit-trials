"""GA8 known-answer check on Gaia DR3 transit candidates (before DR4; the DR4 version waits for DR4's own list).

Expected:
 - 'planet' rows: confirmed planet hosts whose Gaia DR3 period is the known period or a harmonic GA8 tries
   (x1, x2, x1/2, x3, x1/3; TTS-0041 sample_known.csv known_match). GA8 should PASS these.
 - 'planet_off' rows: hosts whose Gaia period is another ratio (e.g. 7/10 of the true one). GA8 is not meant to
   find these (their true period is not one Gaia allows); listed to show what happens.
 - 'planet_tesscut' rows: 4 of the same planets pushed through our own TESScut light curve (no SPOC/QLP), to test
   the image recipe on real planets. Should PASS where TESS is deep enough.
 - 'ruled_out_0041' rows: stars TTS-0041 found that TESS rules out Gaia's dip at Gaia's period. Should NOT pass.
Gaia's single DR3 period stands in for DR4's top-10 list (harmonics added by GA8 as usual).
   python3 -I scripts/ga8_known_answers.py [N_WORKERS]  -> ga8/known_answers_v1.csv, ga8/known_answers_v1.json
"""
import os, sys, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, pandas as pd
import ga8_tess as g8
from multiprocessing import Pool

TT = os.environ.get('TT_REPO', '/home/user/transit-trials')
K = pd.read_csv(os.path.join(TT, 'searches/TTS-0041/data/sample_known.csv'), keep_default_na=False)
G = pd.read_csv(os.path.join(TT, 'searches/TTS-0041/data/gaia_period_check_all.csv'))


def jobs():
    km = K[(K.host.astype(str) == 'True') & (K.known_match.astype(str) != 'null') & (K.tic.astype(str) != '')].copy()
    km['ratio'] = [tuple(json.loads(x)[1:]) for x in km.known_match]
    cov = {(1, 1), (1, 2), (2, 1), (1, 3), (3, 1)}
    pl = km[km.ratio.isin(cov)].sort_values('source_id').head(12)
    off = km[~km.ratio.isin(cov)].sort_values('source_id').head(4)
    out = [dict(kind='planet', row=r) for r in pl.to_dict('records')]
    out += [dict(kind='planet_off', row=r) for r in off.to_dict('records')]
    out += [dict(kind='planet_tesscut', row=r) for r in pl.head(4).to_dict('records')]
    ro = G[G.ruled_out.astype(str) == 'True']
    S = K.set_index('tic')
    for t in ro.tic:
        if t in S.index:
            out.append(dict(kind='ruled_out_0041', row=S.loc[t].to_dict() | dict(tic=t)))
    return out


def one(j):
    r = j['row']; tic = int(r['tic'])
    P = float(r['transit_period'])
    gd = 1 - 10 ** (-0.4 * float(r['transit_depth']) / 1000)
    dur = float(np.clip(float(r['transit_duration']), 1 / 24, 0.15 * P))
    from transit import data
    try:
        st = data.star(tic, gaia=False)
    except Exception:
        st = {}
    cr = st.get('contratio', np.nan) if isinstance(st, dict) else np.nan
    t0 = time.time()
    L = src = None
    if j['kind'] == 'planet_tesscut':
        try:
            L, src = g8.tesscut_lightcurve(tic), 'tesscut15'
        except Exception as e:
            return dict(kind=j['kind'], tic=tic, why='tesscut: %r' % (e,))
    m = g8.measure(tic, [P], gd, dur, cr, star=st, L=L, source=src)
    m.update(kind=j['kind'], P_gaia=P, secs=round(time.time() - t0, 1))
    m.pop('limits', None) if False else None
    return m


if __name__ == '__main__':
    g8.check_rule_file()
    J = jobs()
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        rows = p.map(one, J)
    cut = g8.run_cutoff(rows)
    for r in rows:
        r['verdict'], r['reason'] = g8.decide(r, cut)
        r['max_limit'] = max(r['limits']) if r.get('limits') else np.nan
        r.pop('limits', None)
    df = pd.DataFrame(rows)
    os.makedirs(os.path.join(HERE, '..', 'ga8'), exist_ok=True)
    df.to_csv(os.path.join(HERE, '..', 'ga8', 'known_answers_v1.csv'), index=False)
    summ = dict(run_cutoff=cut, rule_sha256=g8.RULE_SHA256,
                counts={k: df[df.kind == k].verdict.value_counts().to_dict() for k in df.kind.unique()})
    json.dump(summ, open(os.path.join(HERE, '..', 'ga8', 'known_answers_v1.json'), 'w'), indent=1, default=float)
    pd.set_option('display.width', 250)
    print(df[['kind', 'tic', 'source', 'P_gaia', 'gaia_depth', 'contratio', 'snr', 'null_snr', 'depth', 'events_ok',
              'max_limit', 'verdict', 'secs']].round(4).to_string())
    print(json.dumps(summ, indent=1, default=float))
