"""Add the mirror value (periodic_gates_v9 gate G1_mirror, DIPLO 0.6) to the scorecard's stored measurements.

In plain words: the scorecard's quick part re-judges measurements stored long ago instead of measuring again. The mirror
test needs one number those measurements don't have: how strong the signal's period is in the light curve turned the
other way up. Without it the gate says "not measured", which never passes, so every known planet would count as lost.
This tool measures that one number for every stored row and writes it to a companion file next to the stored one
(`<file>.mirror.jsonl.gz`, one line per stored line, same order). The stored files are not changed; the scorecard
merges the companion in when it reads them (tools/scorecard.py `_jsonl`).

- Rows from a search (they carry the search score `sde` and its mode): `mirror_sde` only, at that period and score.
- Rows of the settled-TOI answer key (TTS-0055), measured at the TOI period, not found by a search: their stored
  `sde` is a stand-in (99) because no search was run. The mirror test compares against the signal's own strength, so
  this tool measures both the own strength and the mirror at the TOI period, the same way, for both scores, and keeps
  the score where the own strength is larger (`sde`, `search_mode`, `mirror_sde` in the companion). The stand-in is
  only used by G0_stat, which the answer key leaves out. These are measured at the TOI period even when it is longer
  than a search of that star could try (one-sector stars).
- Light curves: TESS-SPOC, or QLP for stars that have no TESS-SPOC curve (TTS-0019, TTS-0022 searched QLP).
- On notch-cleaned (young, spotted) light curves, mirror boxes within the cleaner's reach of the signal's own dips
  are skipped (DIPLO 0.6 refinement, docs/MIRROR.md there), using the stored vetted mid-time and length.
- Both ways up are prepared with today's cleaning (DIPLO `transit.periodic.prep`); the period range starts at 0.5 d
  as the searches did, or just below a shorter TOI period.

    python3 tools/mirror_fill.py [--procs 4]          # every scorecard file below; resumes
"""
import argparse, gzip, json, math, os, sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ['searches/TTS-0013/data/toi_triage.jsonl.gz', 'searches/TTS-0013/data/periodic_null_triage.jsonl.gz',
         'searches/TTS-0055/data/answer_key_small.jsonl.gz'] + \
        [f'searches/{s}/data/triage_inv.jsonl.gz' for s in ('TTS-0014', 'TTS-0017', 'TTS-0018', 'TTS-0019', 'TTS-0022', 'TTS-0021')]


def companion(path):
    return path[:-len('.jsonl.gz')] + '.mirror.jsonl.gz'


def _strength(prepped, star, P, mode, own=None, **kw):
    """Strength at P. `own` = (t0, dur) of the signal when this is its mirror light curve: boxes on its own dips are
    skipped on notch-cleaned curves, exactly as DIPLO's transit.vet.measure does (vet.mirror_exclude)."""
    from transit import vet
    ex = vet.mirror_exclude(prepped, star, *own) if own else None
    return vet.mirror_sde(prepped, star, dict(P=P, mode=mode), exclude=ex, pmin=min(0.5, 0.8 * P), **kw)


def _load_qlp(tic):
    """QLP light curve with the column mapping TTS-0019 and TTS-0022 used (their scripts/qlp.py): KSPSAP_FLUX as the
    flux, QUALITY == 0, SAP_X / SAP_Y centroids, SAP_BKG background."""
    from transit import data
    d = data.lc.lightcurve(int(tic), 'qlp')
    if d is None or len(d.get('time', [])) == 0:
        raise data.Unavailable('no QLP light curve in the archive')

    class _B(dict):
        meta = {}
    b = _B(time=d['time'], sector=d['sector'], pdcsap_flux=d['kspsap_flux'], pdcsap_flux_err=d['kspsap_flux_err'],
           quality=d['quality'], sap_bkg=d['sap_bkg'], mom_centr1=d['sap_x'], mom_centr2=d['sap_y'])
    b.meta = getattr(d, 'meta', {})
    return data.from_bundle(b)


def one_star(job):
    """job = (tic, [(line index, row)]) -> [(line index, fields)]."""
    from transit import data, periodic
    tic, rows = job
    out = []
    L = None
    for load in (lambda: data.load(int(tic)), lambda: _load_qlp(int(tic))):   # TESS-SPOC, else QLP as those searches
        try:
            L = load(); break
        except Exception as e:
            err = f'{type(e).__name__}: {e}'
    if L is None:
        return [(i, dict(mirror_error=err)) for i, _ in rows]
    cache = {}

    def prep(inv, star):
        if inv not in cache:
            try:
                cache[inv] = periodic.prep(L, invert=inv, star=star)
            except Exception:
                cache[inv] = None
        return cache[inv]

    for i, r in rows:
        star = r.get('star') or {}
        try:
            if 'V' in r:                                   # answer key: measured at the TOI period
                V = r['V']; P = float(V['P'])
                own, mir = prep(False, star), prep(True, star)
                best = None
                for mode in ('semi', 'coherent'):
                    # measured at the TOI period even where a search could not reach it (one-sector stars)
                    s = _strength(own, star, P, mode, span_limit=False) if own else math.nan
                    m = _strength(mir, star, P, mode, own=(float(V['t0']), float(V['dur_h']) / 24), span_limit=False) if mir else math.nan
                    if s == s and (best is None or s > best[0]):
                        best = (s, mode, m)
                out.append((i, dict(sde=best[0], search_mode=best[1], mirror_sde=best[2]) if best else {}))
            else:
                V = r['vet']; inv = bool(r.get('invert'))
                mir = prep(not inv, star)
                m = _strength(mir, star, float(V['P']), V.get('search_mode'), own=(float(V['t0']), float(V['dur_h']) / 24)) if mir else math.nan
                out.append((i, dict(mirror_sde=m)))
        except Exception as e:
            out.append((i, dict(mirror_error=f'{type(e).__name__}: {e}')))
    return out


def fill(path, procs=4):
    comp = companion(path)
    if os.path.exists(comp):
        print('done already:', comp); return
    with gzip.open(path, 'rt') as fh:
        lines = [json.loads(l) for l in fh if l.strip()]
    by = {}
    for i, r in enumerate(lines):
        if 'vet' in r or 'V' in r:
            by.setdefault(r['tic'], []).append((i, r))
    res = [{} for _ in lines]
    with Pool(procs) as pool:
        for k, part in enumerate(pool.imap_unordered(one_star, list(by.items()))):
            for i, f in part:
                res[i] = {a: (None if isinstance(b, float) and b != b else b) for a, b in f.items()}
            if k % 20 == 0:
                print(os.path.basename(os.path.dirname(os.path.dirname(path))), k + 1, '/', len(by), flush=True)
    tmp = comp + '.tmp'
    with gzip.open(tmp, 'wt') as fh:
        for f in res:
            fh.write(json.dumps(f) + '\n')
    os.replace(tmp, comp)
    print('wrote', comp, sum(1 for f in res if f.get('mirror_sde') is not None), 'of', len(by and lines), flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--procs', type=int, default=4)
    a = ap.parse_args()
    for f in FILES:
        fill(os.path.join(ROOT, f), a.procs)
