"""Answer key for the small-planet gates: settled small TOIs measured at their TOI period with the shared toolkit.
The scorecard (tools/scorecard.py, small_planets_kept / small_fps_caught) replays these frozen measurements through
the current gates on every pull request, so loosening a gate shows its cost in false positives let through
(docs/METHOD_AUDIT.md finding 1).

Rules written down before any scoring (process guide, lesson 19):
- sample: TOIs with TFOPWG disposition CP or KP (planets) or FP (false positives), TOI planet radius under 8 Earth
  radii, period 0.5-30 d, one TOI per star (stars with several TOIs are left out), 150 of each drawn at random
  (seed 2027) from those whose star has a TESS-SPOC light curve; the 24 TOIs of the scorecard's own known-TOI line
  are left out so the two lines stay independent;
- each signal is measured once at its TOI period (vet.measure) and stored with the star's radius and mass;
- a planet is KEPT if every quality gate passes; a false positive is CAUGHT if any quality gate fails. The search-score
  gate and the 'already known' gates are skipped (the signal is given, not searched). Unmeasured counts as neither;
- half the stars (even sha256 of the TIC number, scorecard.dev_half) are the development half and count toward the
  baseline. The other half is locked: printed by `scorecard.py --locked`, never used to choose between gate versions.
   python3 scripts/answer_key_small.py [N_EACH]  ->  data/answer_key_small.jsonl.gz, data/answer_key_small_summary.json"""
import sys, os, json, gzip, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, '/mnt/project-files/shared-data')
import pandas as pd
from multiprocessing import Pool
import lccache as lc
import scorecard as sc
from transit import data, vet
from transit.outcome import jsonable

N_EACH = int(sys.argv[1]) if len(sys.argv) > 1 else 150
OUT = os.path.join(HERE, '..', 'data')


def sample():
    t = lc.toi_table()
    m = (t['Planet Radius (R_Earth)'] < 8) & t['Period (days)'].between(0.5, 30) & t['TFOPWG Disposition'].isin(['CP', 'KP', 'FP'])
    t = t[m].drop_duplicates('TIC ID', keep=False)
    used = {x['tic'] for x in sc._tois()}
    t = t[~t['TIC ID'].astype(int).isin(used)]
    out = []
    for grp, disp in (('planet', ['CP', 'KP']), ('fp', ['FP'])):
        rows = t[t['TFOPWG Disposition'].isin(disp)].sample(frac=1, random_state=2027)
        out.append([dict(group=grp, tic=int(r['TIC ID']), toi=str(r['TOI']), P=float(r['Period (days)']),
                         dur_h=float(r['Duration (hours)']), t0=float(r['Epoch (BJD)']) - 2457000,
                         toi_rp=float(r['Planet Radius (R_Earth)']), disposition=str(r['TFOPWG Disposition']),
                         comment=str(r['Comments'])[:200]) for _, r in rows.iterrows()])
    return out, str(t.attrs.get('fetched_utc'))


def one(c):
    try:
        L = data.load(c['tic']); st = data.star(c['tic'], gaia=False)
    except data.Unavailable as e:
        return dict(c, error=str(e)[:200])
    try:
        peak = dict(P=c['P'], dur=max(c['dur_h'] / 24, 0.02), sde=99.0, mode='semi', dP=c['P'] * 1e-4)
        V = vet.measure(L, st, peak)
        return dict(c, V=V, star=dict(rad=st['rad'], mass=st['mass']), n_sectors=int(len(set(L['s']))),
                    alias_jump=bool(abs(V['P'] / c['P'] - 1) > 0.003))
    except Exception as e:
        return dict(c, error=f'{type(e).__name__}: {e}'[:200])


if __name__ == '__main__':
    (pl, fp), fetched = sample()
    cands = [x for pair in zip(pl, fp) for x in pair]             # alternate, so both groups fill at the same pace
    counts = {'planet': 0, 'fp': 0}; skipped = 0; t0 = time.time()
    path = os.path.join(OUT, 'answer_key_small.jsonl.gz')
    with Pool(4) as p, gzip.open(path, 'wt') as fh:
        for r in p.imap(one, cands):
            if 'error' in r:
                skipped += 1; continue                            # no light curve or no measurement: not in the key
            if counts[r['group']] >= N_EACH:
                continue
            counts[r['group']] += 1
            fh.write(json.dumps(jsonable(r)) + '\n'); fh.flush()
            if all(v >= N_EACH for v in counts.values()):
                break
        p.terminate()
    json.dump(dict(counts=counts, skipped_no_data=skipped, toi_list_fetched_utc=fetched, seed=2027,
                   seconds=round(time.time() - t0)), open(os.path.join(OUT, 'answer_key_small_summary.json'), 'w'), indent=1)
    print('done', counts, 'skipped', skipped, round(time.time() - t0), 's')
