"""Run the existing, frozen tests that were missing on existing cases (2026-11-26).
No check, cutoff or search code is changed: this only calls tools/vetting_gates.py (vetting_gates_v1),
tools/gates.py (periodic_gates_v4: rotation and seasons gates) and the shared toolkit's vet step.
Writes data/results.json; one verdicts row per star x test (record.py)."""
import sys, os, json, math, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import vetting_gates as vg, gates
from transit import data, vet, known

# Ephemerides: ExoFOP TOI list (fetched_utc in results.json) or the case's own facts (case.yaml).
TARGETS = {  # tic: (kind, P days, duration h, depth ppm, source)
    177037840: ('planet', 11.243233986241624, 3.389, 537.9, 'TOI-7900.01'),
    235057120: ('planet', 13.174281238060736, 3.066, 612.7, 'TOI-7552.01'),
    237926599: ('planet', 11.182743344116105, 2.517, 1594.5, 'TOI-7879.01'),
    238334463: ('planet', 6.168225285165661, 6.465, 2138.7, 'TOI-7737.01'),
    25154148:  ('planet', 27.483925441287084, 12.596, 534.1, 'TOI-7673.01'),
    279475441: ('planet', 2.681220771021437, 1.449, 602.9, 'TOI-7871.01'),
    384482338: ('planet', 3.672716136771796, 5.400, 2986.6, 'TOI-7766.01'),
    4206066:   ('planet', 3.1827878402870677, 1.775, 461.5, 'TOI-7930.02'),
    38699429:  ('planet', 11.718161, 1.43, 29000.0, 'case.yaml facts'),
    402710280: ('planet', 36.340, 4.0, 1938.0, 'case.yaml facts (duration: starting guess, refined)'),
    307036187: ('impostor', 2.840458807904285, 2.747, 1270.7, 'TOI-7555.01'),
    45636452:  ('impostor', 26.65561501678556, 1.779, 5008.3, 'TOI-7761.01'),
    278139343: ('impostor', 6.2016, 1.9, 1476.0, 'case.yaml facts'),
    193980106: ('single', None, 8.8, 6780.0, 'case.yaml facts'),
}
LC_GATES = {'G1_rot': 'rotation', 'G1_seasons': 'seasons'}


def num(x):
    try:
        x = float(x); return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def retry(fn, *a, tries=4):
    import time
    for i in range(tries):
        try:
            return fn(*a)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def rv_row(sid):
    """Gaia DR3 RV columns for one source (the TIC lookup row does not always carry them)."""
    import urllib.parse, urllib.request, io, pandas as pd
    q = (f"SELECT source_id, rv_method_used, radial_velocity_error, rv_nb_transits FROM gaiadr3.gaia_source "
         f"WHERE source_id={int(sid)}")
    txt = urllib.request.urlopen(vg.TAP, urllib.parse.urlencode({'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv',
                                                                 'QUERY': q}).encode(), timeout=120).read().decode()
    rows = pd.read_csv(io.StringIO(txt)).to_dict('records')
    return rows[0] if rows else None


def run_one(tic, kind, P, dur_h, depth_ppm, src, vcal, pcal):
    r = dict(kind=kind, P=P, ephemeris=src, tests={})
    try:
        g = data.lc.gaia_for_tic(tic)
        r['gaia'] = {k: g.get(k) for k in ('source_id', '_match', 'ra', 'dec', 'phot_g_mean_mag', 'rv_method_used',
                                         'radial_velocity_error', 'rv_nb_transits')}
    except Exception as e:
        g = None; r['gaia_error'] = repr(e)
    rv = None
    if g:
        try:
            rv = retry(rv_row, g['source_id']); r['gaia'].update(rv or {})
        except Exception as e:
            r['rv_query_error'] = repr(e)
    o, v, d = vg.gaia_rv_scatter(rv, vcal)
    r['tests']['gaia_rv_scatter'] = dict(outcome=o, value=v, detail=d)
    if P is not None:
        try:
            ebs = retry(vg.query_eb_neighbours, g['ra'], g['dec'], vcal) if g else None
        except Exception as e:
            ebs = None; r['eb_query_error'] = repr(e)
        o, v, d = vg.gaia_eb_neighbour(P, depth_ppm * 1e-6, (g or {}).get('phot_g_mean_mag'), ebs, vcal)
        r['tests']['gaia_eb_neighbour'] = dict(outcome=o, value=v, detail=d, n_gaia_ebs_within_120=None if ebs is None else len(ebs))
        try:
            try:
                L = data.load(tic); r['lc_source'] = 'tess-spoc'
            except data.Unavailable:
                L = data.load(tic, source='qlp'); r['lc_source'] = 'qlp'
            st = data.star(tic)
            V = vet.measure(L, st, dict(P=P, dur=dur_h / 24))
            kn = known.for_star(tic)
            res = gates.evaluate(V, st, kn['tce_periods'] or [], kn['known_periods'] or [], pcal)
            r['vet'] = {k: V.get(k) for k in ('P', 't0', 'dur_h', 'depth_ppm', 'snr', 'rotP', 'rotPow', 'season_snr', 'oe_sig_scatter', 'sec_sig')}
            for gid, out, val, thr in res.outcomes:
                if gid in LC_GATES:
                    r['tests'][LC_GATES[gid]] = dict(outcome=out, value=val, detail=thr)
        except Exception as e:
            r['lc_error'] = repr(e)
            for k in LC_GATES.values():
                r['tests'][k] = dict(outcome='unmeasured', value=None, detail='light curve not available: ' + repr(e)[:200])
    return r


def main():
    vcal = vg.load(1); pcal = gates.load('periodic_gates', 4)
    p = os.path.join(HERE, '..', 'data', 'results.json')
    out = json.load(open(p)) if os.path.exists(p) else dict(stars={})
    out.update(fetched=known.fetched(), calibration=['calibration/vetting_gates_v1.yaml', 'calibration/periodic_gates_v4.yaml'])
    only = [int(x) for x in sys.argv[1:]] or list(TARGETS)
    for tic in only:
        try:
            out['stars'][str(tic)] = run_one(tic, *TARGETS[tic], vcal, pcal)
        except Exception:
            out['stars'][str(tic)] = dict(error=traceback.format_exc()[-800:])
        print(tic, {k: (v['outcome'], v['value'] if not isinstance(v['value'], list) else 'list') for k, v in out['stars'][str(tic)].get('tests', {}).items()}, flush=True)
    json.dump(out, open(p, 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))


if __name__ == '__main__':
    main()
