"""Verdict rows (shared verdicts table) for TTS-0071: one row per star and test, real and upside-down runs.
Real: search.screened, novelty.known_object (catalogued EB/variable/TOI at the eclipse period, on the star),
gaia.eb_neighbour (a catalogued EB nearby at that period: blended light), verdict (info: the plain class).
Upside-down: search.screened, and null_survivor rows for upside-down signals that passed every other gate.
Needs TT_MODEL (docs/MODELS.md)."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pandas as pd
from transit import record
MODEL = os.environ.get('TT_MODEL') or sys.exit('set TT_MODEL')
D = os.path.join(HERE, '..', 'data')
S = pd.read_csv(os.path.join(D, 'stars.csv'))
nc = json.load(open(os.path.join(D, 'null_cutoffs.json')))
SAMPLE, TV = 'gaia-dark-partner-eclipses-s1', 'periodic_gates_v6;null-cutoffs-TTS-0071'
src = 'searches/TTS-0071/README.md'
real = record.Recorder(SAMPLE, TV, MODEL, data_kind='real', source=src)
inv = record.Recorder(SAMPLE, TV, MODEL, data_kind='inverted', source=src)
for r in S.itertuples():
    tic = int(r.tic)
    if r.cls == 'unmeasured':
        real.unmeasured(tic, 'search.screened', r.why); continue
    real.screened(tic, int(r.n_eclipse_signals), None)
    inv.screened(tic, int(r.n_null_signals), None)
    if r.n_eclipse_signals > 0:
        sid = f'P={r.P:.5f}d'
        real.run.add(tic, 'novelty.known_object', 'fail' if r.cls in ('known EB on the star', 'known to NASA (TOI/TCE)') else 'pass',
                     value=r.P, threshold='period match n/m<=10 within 0.3%; VSX/Gaia EB <= 3", TOI/CTOI/TCE',
                     signal_id=sid, reason=r.why if isinstance(r.why, str) else '')
        real.run.add(tic, 'gaia.eb_neighbour', 'fail' if r.cls == 'light from a known EB nearby' else 'pass',
                     value=r.P, threshold='VSX/Gaia DR3 EB 3-120" at matching period', signal_id=sid,
                     reason=r.why if r.cls == 'light from a known EB nearby' else '')
        real.verdict(tic, sid, 'info', f'{r.cls}; eclipse P {r.P:.4f} d vs Gaia orbit {r.gaia_P:.1f} d')
    else:
        real.verdict(tic, '', 'info', r.cls)
for p in nc['null_passers']:
    inv.null_survivor(int(p['tic']), f"P={p['P']:.5f}d", sde=p['sde'], mode=p['mode'])
print(real.flush(), inv.flush())
