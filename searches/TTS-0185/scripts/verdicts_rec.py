"""Verdict rows (one per star and test) for the H-0169 tilt test: search.screened for real and upside-down runs (or unmeasured),
novelty.known_object for stars with dips at Gaia's period, one info verdict per star. Deeper tests (pixel, TRICERATOPS) were not run
for the leads; TRICERATOPS is recorded unmeasured. Needs TT_MODEL. Run from searches/TTS-0185/data."""
import os, sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import pandas as pd, verdicts as vd
from transit import record
MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL')
S = pd.read_csv('stars.csv'); M = pd.read_csv('matches.csv')
SAMPLE, TV = 'gaia-dr4-tilted-orbits-h0169', 'periodic_gates_v8 search cuts;gaia-period-match-TTS-0152'
src = 'searches/TTS-0185/README.md'
real = record.Recorder(SAMPLE, TV, MODEL, data_kind='real', source=src, vd=vd)
inv = record.Recorder(SAMPLE, TV, MODEL, data_kind='inverted', source=src, vd=vd)
for r in S.itertuples():
    tic = int(r.tic)
    if r.cls == 'unmeasured':
        real.unmeasured(tic, 'search.screened', str(r.why)); inv.unmeasured(tic, 'search.screened', str(r.why)); continue
    nr = int(((M.tic == tic) & ~M.invert).sum()); ni = int(((M.tic == tic) & M.invert).sum())
    real.screened(tic, nr, None); inv.screened(tic, ni, None)
    if r.cls == 'no dips at Gaia period':
        real.verdict(tic, '', 'info', f'no signal at Gaia DR4 orbit period {r.gaia_P:.3f} d'); continue
    sid = f'P={r.P_orbit_tess:.4f}d'
    known = r.cls.startswith('known')
    real.run.add(tic, 'novelty.known_object', 'fail' if known else 'pass', value=r.P_orbit_tess,
                 threshold='TESS EB cat, TESS Ten Thousand, SuperWASP, VSX at the star, TOI/CTOI/TCE, TESS-SPOC FFI report', signal_id=sid,
                 reason=str(r.why) if isinstance(r.why, str) else '')
    if not known:
        real.unmeasured(tic, 'fpp.triceratops', 'not run: hunch test measured a match rate, not leads; about 70 min per star', signal_id=sid)
    real.verdict(tic, sid, 'info', f'{r.cls}; dips at {r.P_orbit_tess:.4f} d vs Gaia DR4 orbit {r.gaia_P:.4f} d')
print(real.flush(), inv.flush())
