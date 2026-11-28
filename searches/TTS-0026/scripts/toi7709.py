"""TOI-7709.01 (TIC 399789568, P = 20.9203 d): its search scores with the all-data score starting where it
used to (a third of the median season) and over the whole range. Writes data/toi7709.json.

  python3 toi7709.py OUT.json
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../../../tools'))
import gates  # noqa: E402
from transit import data, periodic, vet  # noqa: E402

TIC, P0 = 399789568, 20.9203


def old_start(t, pmin):
    lens = [t[i[-1]] - t[i[0]] for i in periodic.seasons(t) if len(i) > 50]
    return max(pmin, (np.median(lens) if lens else 27.0) / 3.0)


def hits(res, mode=None):
    """Kept peaks at the period or at half of it (the search keeps one peak per family of aliases;
    vetting folds a half-period alias back to the true period)."""
    return [p for p in res['peaks'] if (mode is None or p['mode'] == mode)
            and any(abs(p['P'] / (P0 * k) - 1) < 0.003 for k in (1, 0.5))]


def best(res, mode):
    h = hits(res, mode)
    return [dict(P=round(p['P'], 4), sde=round(p['sde'], 2)) for p in sorted(h, key=lambda p: -p['sde'])[:1]] or None


if __name__ == '__main__':
    L = data.load(TIC); st = data.star(TIC)
    pr = periodic.prep(L, star=st)
    t = pr[0]
    out = dict(tic=TIC, period=P0, seasons_days=[round(float(t[i[-1]] - t[i[0]]), 1) for i in periodic.seasons(t)],
               old_all_data_start_days=round(float(old_start(t, 0.5)), 2))
    new = periodic.search(L, st, prepped=pr)
    keep = periodic.coherent_pmin
    periodic.coherent_pmin = old_start
    old = periodic.search(L, st, prepped=pr)
    periodic.coherent_pmin = keep
    out['before'] = dict(per_season_peak=best(old, 'semi'), all_data_peak=best(old, 'coherent'),
                         strongest=[(p['mode'], round(p['P'], 3), round(p['sde'], 1)) for p in old['peaks'][:3]])
    out['after'] = dict(per_season_peak=best(new, 'semi'), all_data_peak=best(new, 'coherent'))
    # the per-season score exactly at the true period (it is not among the kept peaks)
    D0 = periodic.ref_duration(st)
    for mode, P, pw, *_ in periodic._spectra(t, pr[1], pr[2], D0, 0.5, min(100.0, (t[-1] - t[0]) / 1.5)):
        z = periodic.sde(pw); j = np.argmin(abs(P - P0)); w = slice(max(0, j - 30), j + 30)
        out['after'][f'{mode}_sde_at_period'] = round(float(z[w].max()), 2)
    pk = max(hits(new), key=lambda p: p['sde'])
    V = vet.measure(L, st, pk, prepped=pr)
    cal = gates.load('periodic_gates', 5)
    r = gates.evaluate(V, st, [], [], cal)
    out['after'].update(vet_P=round(V['P'], 5), depth_ppm=round(V['depth'] * 1e6), snr=round(V['snr'], 1), ntr=V['ntr'],
                        quality_gates={g: o for g, o, _, _ in r.outcomes if not g.startswith('G0b')})
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
    print(json.dumps(out, indent=1))
