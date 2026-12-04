"""Verdict rows: one per star and test. Real and upside-down: search.screened (or unmeasured); verdict (info) with the
plain class. Needs TT_MODEL."""
import os, sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import pandas as pd, verdicts as vd
from transit import record
MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL')
S = pd.read_csv('stars.csv'); M = pd.read_csv('matches.csv')
SAMPLE, TV = 'gaia-dr4-sb1-lowmass-companions', 'periodic_gates_v8 search cuts;gaia-period-match-TTS-0166'
src = 'searches/TTS-0166/README.md'
real = record.Recorder(SAMPLE, TV, MODEL, data_kind='real', source=src, vd=vd)
inv = record.Recorder(SAMPLE, TV, MODEL, data_kind='inverted', source=src, vd=vd)
for r in S[S.tic.notna()].itertuples():
    tic = int(r.tic)
    if r.cls == 'unmeasured':
        real.unmeasured(tic, 'search.screened', r.why); inv.unmeasured(tic, 'search.screened', r.why); continue
    nr = int(((M.tic == tic) & ~M.invert).sum()); ni = int(((M.tic == tic) & M.invert).sum())
    real.screened(tic, nr, None); inv.screened(tic, ni, None)
    real.verdict(tic, f'P={r.gaia_P:.5f}d', 'info', f'{r.cls} ({r.gaia_id}, Gaia DR4 SB1 period {r.gaia_P:.5f} d); {r.why}'[:300])
print(real.flush(), inv.flush())
