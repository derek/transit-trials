"""Known circumbinary planets: does the search find them, blind?

The search is given only the binary's catalogue period. TESS: TOI-1338 (TIC 260128333). Kepler: the
public Kepler long-cadence light curves of nine Kepler circumbinary hosts (kepler_fetch.py downloads
them to $CBP_BULK, default ~/.cache/cbp-kepler; ~2 MB per star, not kept in the repo).
"Published period" is the planet's catalogue period, used only to judge the answer afterwards.

    python3 kepler_fetch.py 12644769 8572936 9837578 6762829 10020423 4862625 12351927 9632895 6504534
    python3 known_answers.py            # writes ../data/known_answers.json
"""
import sys, os, json, time, pickle, yaml
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))
import numpy as np
from transit import data, circumbinary as cb
from run_sample import GATES, clean, OUT

BULK = os.environ.get('CBP_BULK', os.path.expanduser('~/.cache/cbp-kepler'))
# name, light-curve source, id (TIC or KIC), binary catalogue period (d), published planet period (d)
SYS = [('TOI-1338 b', 'spoc2min', 260128333, 14.6086, 95.2), ('Kepler-16 b', 'kepler', 12644769, 41.08, 228.8),
       ('Kepler-34 b', 'kepler', 8572936, 27.796, 288.8), ('Kepler-35 b', 'kepler', 9837578, 20.734, 131.5),
       ('Kepler-38 b', 'kepler', 6762829, 18.795, 105.6), ('Kepler-47 b', 'kepler', 10020423, 7.4484, 49.5),
       ('Kepler-64 b', 'kepler', 4862625, 20.0002, 138.5), ('Kepler-413 b', 'kepler', 12351927, 10.116, 66.3),
       ('Kepler-453 b', 'kepler', 9632895, 27.322, 240.5), ('Kepler-1661 b', 'kepler', 6504534, 28.163, 175.1)]


def load_kepler(kic):
    d = pickle.load(open(os.path.join(BULK, f'{kic}.pkl'), 'rb'))
    t, f, q, s = d['t'], d['f'], d['q'], d['s']
    fn = np.full(len(t), np.nan)
    for x in np.unique(s):
        m = s == x
        fn[m] = f[m] / np.nanmedian(f[m][q[m] == 0])
    return dict(t=t, f=fn, q=q.astype(np.int64), s=s.astype(np.int16))


def one(name, src, i, Pb, Pp):
    L = load_kepler(i) if src == 'kepler' else data.load(i, src)
    B, info = cb.binary_from_lightcurve(L, Pb)
    out = dict(name=name, src=src, id=i, Pp_published=Pp, binary=info)
    for mode in ('real', 'inverted'):
        t0 = time.time()
        r = cb.search(L, B, invert=(mode == 'inverted'), pmax=400 if src == 'kepler' else cb.PMAX, npeaks=8)
        rows = []
        for p in r['peaks']:
            V = cb.vet(r['prepped'], B, p)
            ch = cb.gate(V, GATES, known=dict(host=False, tce_periods=[]))        # all of these are known planets: K0 not judged here
            V['gates'] = {c.test: c.outcome for c in ch}
            V['first_fail_quality'] = next((c.test for c in ch if c.outcome != 'pass'), None)
            rows.append(V)
        out[mode] = dict(seconds=time.time() - t0, peaks=rows,
                         **{k: r[k] for k in ('n', 'sd', 'n_periods', 'n_swings', 'pmin', 'pmax', 'eclipse_frac')})
    return out


if __name__ == '__main__':
    res = []
    for s in SYS:
        o = one(*s); res.append(o)
        q = [p for p in o['real']['peaks'] if p['first_fail_quality'] is None]
        b = max(q, key=lambda p: p['snr'], default=None)
        print(s[0], 'published', s[4], '| best passing peak:', b and (round(b['P'], 2), round(b['snr'], 1), b['ntr']),
              '| null best passing:', max((p['snr'] for p in o['inverted']['peaks'] if p['first_fail_quality'] is None), default=0), flush=True)
    os.makedirs(OUT, exist_ok=True)
    json.dump(clean(res), open(os.path.join(OUT, 'known_answers.json'), 'w'), indent=0)
