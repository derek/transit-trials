"""Plain class per sample star -> stars.csv."""
import json, pandas as pd, numpy as np
s = pd.read_csv('sample.csv'); M = pd.read_csv('matches.csv'); num = json.load(open('numbers.json'))
D = pd.read_csv('inject.csv'); C = pd.read_csv('catalogues.csv')
bad = {int(x[0]): x[1] for x in num['unmeasured_list']}
WAVE = {188735313: 'delta Scuti / gamma Dor pulsator (VSX); smooth wave at the Gaia period and half of it, as strong upside down (score 83 vs 98): not a dip',
        }
KNOWN = {123482865: ('known transiting companion recovered', 'TOI 569.01 (published brown dwarf, 6.556 d): dip at Gaia period, score 82; positive control'),
         30540538: ('known system, dip at Gaia period', 'already in the TESS eclipsing-binary catalogue and has 9 SPOC TCEs at 1.5998 d (Ap star, VSX); an eclipsing pair, not a new find'),
         211414372: ('not at Gaia period', 'one dip series at 1.6274 d (0.22%, 1.3 h) that is 0.57% (57 sigma) away from half the Gaia period; matched only by the 1% tolerance; too short for this 2.6 Rsun star: unconfirmed signal, ignore')}
rows = []
for r in s.itertuples():
    tic = None if pd.isna(r.tic) else int(r.tic)
    mr = M[(M.tic == tic) & ~M.invert] if tic else M.iloc[0:0]
    if tic is None: cls, why = 'unmeasured', 'no TIC star carries this Gaia id'
    elif tic in bad: cls, why = 'unmeasured', bad[tic]
    elif tic in KNOWN: cls, why = KNOWN[tic]
    elif tic in WAVE: cls, why = 'wave, not a dip', WAVE[tic]
    elif len(mr): cls, why = 'known transiting companion recovered', f'{r.known_system}: dip at {mr.sort_values("sde").iloc[-1].P:.5f} d'
    elif isinstance(r.known_system, str): cls, why = 'known system, no dip', f'{r.known_system}: no dip at Gaia period'
    else: cls, why = 'no dip at Gaia period', ''
    rows.append(dict(gaia_id=r.gaia_candidate_id, source_id=r.source_id, tic=tic, known_system=r.known_system,
                     gaia_P=r.period, gaia_P_err=r.period_error, K_kms=r.semi_amplitude_primary, msini_MJ=round(r.msini_MJ, 1),
                     transit_prob=round(r.transit_prob, 3), Tmag=r.Tmag, cls=cls, why=why))
S = pd.DataFrame(rows); S.to_csv('stars.csv', index=False); print(S.cls.value_counts())
