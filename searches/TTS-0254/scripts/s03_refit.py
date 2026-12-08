"""Step 6: our own from-scratch refit of Gaia DR4 per-visit (epoch) positions for one star.
Usage: s03_refit.py SIZES_TXT OUT_JSON SOURCE_ID [SOURCE_ID ...]
For each star: read its epoch astrometry from the ESA bulk Parquet files (Golden_sample/EpochAstrometryGoldenSample, same data
as DataLink; about 1 in 3 stars is missing there -> 'unmeasured: no epoch data'), reduce to along-scan points (bh_gb5), fit one orbit
from scratch (never starting from Gaia's solution), and redo the whole fit on N shuffled copies. A star counts as 'orbit recovered'
only if its real improvement beats every shuffled copy. A fit failure is 'unmeasured', never a pass."""
import sys, json, time, traceback
import numpy as np, pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
sys.path.insert(0, 'ops/gaia-dr4/scripts')
import rr, bh_gb5 as G

TABLE = 'Golden_sample/EpochAstrometryGoldenSample'
N_SHUFFLE = 60
B12 = '0123456789AB'


def locate(sid, sizes):
    hp = sid >> 35
    name = B12[hp >> 24] + ''.join(str((hp >> 2 * (12 - k)) & 3) for k in range(1, 13))
    return [f for f in sizes if name.startswith(f.split('region=')[1].split('/')[0])]


def read_star(sid, sizes):
    files = locate(sid, sizes)
    def one(f):
        t, _, n, _, _ = rr.rows(TABLE + '/' + f, [sid])
        return t
    with ThreadPoolExecutor(6) as ex:
        hits = [t for t in ex.map(one, files) if t is not None and t.num_rows]
    return hits[0] if hits else None


def passes(t):
    rows = []
    for r in t.to_pylist():
        r = {k: (np.array(v, float) if isinstance(v, list) and k != 'used_by_agis_al' else v) for k, v in r.items()}
        u = np.asarray(r['used_by_agis_al'], bool)
        for k in ('scan_pos_angle', 'parallax_factor_al'):
            v = np.atleast_1d(np.asarray(r[k], float))
            r[k] = float(np.mean(v[u]) if (v.size == u.size and u.any()) else np.mean(v))
        rows.append(r)
    return G.transits_from_epoch_astrometry(rows)


def main():
    sizes = [l.split('\t')[0][2:] for l in open(sys.argv[1]) if 'parquet' in l]
    out = {}
    for s in sys.argv[3:]:
        sid = int(s); t0 = time.time(); rec = dict(source_id=s)
        try:
            tab = read_star(sid, sizes)
            if tab is None:
                rec.update(status='unmeasured', reason='no epoch astrometry in the bulk files')
            else:
                d = passes(tab)
                rec['n_passes'] = int(len(d['t'])); rec['baseline_d'] = float(np.ptp(d['t']))
                r = G.refit(d, n_shuffle=N_SHUFFLE, n_starts=12, jackknife=False, processes=2)
                rec.update(status='measured', period=r['period'], period_err=r['period_err'], e=r['e'], a0_mas=r['a0'], plx=r['plx'],
                           dchi2=r['dchi2'], shuffle_max_dchi2=r['shuffle_max_dchi2'], n_shuffle=r['n_shuffle'],
                           beats_shuffles=bool(r['dchi2'] > r['shuffle_max_dchi2']))
                # Rule added 7 Dec 2026 after star 1136299607511249920 (motivated_by that star: its fit ran to a 281,000-day, e 0.98
                # orbit, i.e. a smooth trend): an orbit counts only if it beats every shuffle AND closes inside the data
                # (period under 1.5 x the time span, e under 0.95). Otherwise it is 'trend only'. Applied to every star alike.
                ok_shape = rec['period'] < 1.5 * rec['baseline_d'] and rec['e'] < 0.95
                rec['orbit_recovered'] = bool(rec['beats_shuffles'] and ok_shape)
                rec['kind'] = 'orbit' if rec['orbit_recovered'] else ('trend only' if rec['beats_shuffles'] else 'nothing beyond a straight line')
        except Exception as e:      # noqa: BLE001
            rec.update(status='unmeasured', reason=f'{type(e).__name__}: {e}'[:300], trace=traceback.format_exc()[-400:])
        rec['seconds'] = round(time.time() - t0)
        out[s] = rec; print(rec, flush=True)
        json.dump(out, open(sys.argv[2], 'w'), indent=1)


if __name__ == '__main__':
    main()
