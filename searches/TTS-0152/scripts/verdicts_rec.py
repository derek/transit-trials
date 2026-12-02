"""Verdict rows: one per star and test. Real: search.screened (or unmeasured), novelty.known_object for stars with
eclipses at Gaia's period, verdict (info: plain class). Upside-down: search.screened. Needs TT_MODEL."""
import os, sys, json
sys.path.insert(0, '/mnt/project-files/shared-data')
import pandas as pd, verdicts as vd
from transit import record
MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL')
S = pd.read_csv('stars.csv'); M = pd.read_csv('matches.csv')
SAMPLE, TV = 'gaia-dr4-edgeon-orbits-s1', 'periodic_gates_v8 search cuts;gaia-period-match-TTS-0152'
src = 'searches/TTS-0152/README.md'
real = record.Recorder(SAMPLE, TV, MODEL, data_kind='real', source=src, vd=vd)
inv = record.Recorder(SAMPLE, TV, MODEL, data_kind='inverted', source=src, vd=vd)
for r in S.itertuples():
    tic = int(r.tic)
    if r.cls == 'unmeasured':
        real.unmeasured(tic, 'search.screened', r.why); inv.unmeasured(tic, 'search.screened', r.why); continue
    nr = int(((M.tic == tic) & ~M.invert).sum()); ni = int(((M.tic == tic) & M.invert).sum())
    real.screened(tic, nr, None); inv.screened(tic, ni, None)
    if r.cls == 'no dips at Gaia period':
        real.verdict(tic, '', 'info', f'no signal at Gaia DR4 orbit period {r.gaia_P:.3f} d'); continue
    sid = f'P={r.P_orbit_tess:.4f}d'
    real.run.add(tic, 'novelty.known_object', 'fail' if r.cls.startswith('known') else 'pass', value=r.P_orbit_tess,
                 threshold='period match n/m<=10 within 0.3%; TESS EB cat, VSX <=3", TOI/CTOI/TCE, TESS-SPOC FFI report',
                 signal_id=sid, reason=str(r.why) if isinstance(r.why, str) else '')
    real.verdict(tic, sid, 'info', f'{r.cls}; eclipses at {r.P_orbit_tess:.4f} d vs Gaia DR4 orbit {r.gaia_P:.4f} d')
print(real.flush(), inv.flush())
