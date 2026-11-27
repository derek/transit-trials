"""Run the information-only Kepler/K2 checks (tools/transit/kepler.py, calibration/kepler_v1.yaml) on every settled
TOI in the Kepler field from the vetting-tests answer key (searches/vetting-tests-2026-11-26), using the TOI's own
period, mid-time, duration and depth. Shows how often each check flags real planets and false positives.

    python3 searches/kepler-check-2026-11-27/scripts/validate.py [--record]
"""
import gzip, json, os, sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from transit import kepler  # noqa: E402

DATA = '/mnt/project-files/discovery-vetting-tests/data'
MODEL = 'claude-opus-5-5'


def sample():
    ak = pd.read_csv(os.path.join(DATA, 'answer_key.csv'))
    g = {r['tic']: r for r in (json.loads(l) for l in gzip.open(os.path.join(DATA, 'gaia.jsonl.gz')))}
    ak['ra'] = [(g.get(int(t)) or {}).get('ra') for t in ak.tic]
    ak['dec'] = [(g.get(int(t)) or {}).get('dec') for t in ak.tic]
    return ak[(ak.ra > 279) & (ak.ra < 302) & (ak.dec > 36) & (ak.dec < 53)]      # the Kepler field


def one(r):
    o = dict(toi=r.TOI, tic=int(r.tic), label=int(r.label), split=r.split, comment=str(r.Comments)[:80])
    try:
        cs = kepler.run(int(r.tic), P=r.P, t0=r.t0_btjd, dur=r.dur_h / 24, depth=r.depth_ppm_toi * 1e-6)
    except Exception as e:                 # kepler.run should never raise; record it if it does
        o['error'] = f'{type(e).__name__}: {e}'[:200]
        return o
    for c in cs:
        k = c.test.split('.')[1]
        o[k + '_flag'] = c.extra.get('flag'); o[k + '_value'] = c.value; o[k + '_reason'] = c.reason
    return o


def main():
    s = sample()
    with ThreadPoolExecutor(4) as ex:
        out = list(ex.map(one, s.itertuples()))
    d = pd.DataFrame(out)
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    d.to_csv(os.path.join(HERE, 'data', 'kepler_field_tois.csv'), index=False)
    lines = ['# Numbers (recomputed by scripts/validate.py from data/kepler_field_tois.csv)', '',
             f'Settled TOIs in the Kepler field: {len(d)} ({int((d.label == 1).sum())} planets, '
             f'{int((d.label == 0).sum())} false positives); errors: {int(d.get("error", pd.Series()).notna().sum())}', '',
             '| check | group | measured | flagged |', '| --- | --- | --- | --- |']
    for k in ('transit', 'secondary', 'odd_even'):
        for lab, name in ((1, 'planets'), (0, 'false positives')):
            x = d[d.label == lab][k + '_flag']
            lines.append(f'| kepler.{k} | {name} | {int(x.notna().sum())} of {len(x)} | {int((x == True).sum())} |')  # noqa: E712
    open(os.path.join(HERE, 'numbers.md'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    if '--record' in sys.argv:
        import verdicts as vd
        run = vd.Run(sample='kepler-check-2026-11-27', threshold_version='kepler_v2',
                     code_version=f'searches/kepler-check-2026-11-27/scripts/validate.py;model={MODEL}', data_kind='control')
        for o in out:
            for k in ('transit', 'secondary', 'odd_even'):
                fl = o.get(k + '_flag')
                v = o.get(k + '_value')
                run.add(o['tic'], 'kepler.' + k, 'info', value=None if v is None or v != v else float(v),
                        reason=str(o.get(k + '_reason') or o.get('error', ''))[:300], signal_id=f"TOI-{o['toi']}")
        run.flush()
        print('recorded')


if __name__ == '__main__':
    main()
    os._exit(0)
