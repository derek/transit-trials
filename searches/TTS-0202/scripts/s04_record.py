"""One verdicts row per star for the H-0173 test (info only: a hunch test passes or fails nothing)."""
import sys, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
S = pd.read_csv('searches/TTS-0202/data/stars_h0173.csv')
run = vd.Run(sample='tts0202-h0173-updown-only', code_version='TTS-0202 s01-s03;model=claude-opus-5-5',
             threshold_version='none frozen: written in ledger H-0173 + README plan (known pair = EB list or paper; depth limit 0.5)',
             source='searches/TTS-0202/README.md')
for r in S.itertuples():
    if r.known_pair:
        run.add(int(r.tic), 'hunch.h0173_known_pair', 'info', value='known eclipsing pair', reason=f'{r.known_pair_from} ({r.source}); H-0173 test only')
    else:
        run.add(int(r.tic), 'hunch.h0173_known_pair', 'unmeasured' if r.literature_status == 'unmeasured' else 'info', value='not on any EB list read',
                reason=f'VSX, TESS Ten Thousand, SuperWASP, Gaia DR3 EB, Prsa+2022, IJspeert+2021 and ADS answered; SIMBAD not reached; literature {r.literature_status} ({r.source})')
print(len(run.rows), run.flush())
