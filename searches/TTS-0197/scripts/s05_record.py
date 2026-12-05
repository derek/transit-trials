import sys,os,pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data')
import verdicts as vd
R=pd.read_csv('searches/TTS-0197/data/phase_gaps.csv')
run=vd.Run(sample='tts0197-h0172-mirror-phase',code_version='phase_test.py;model=claude-sonnet-5-5',threshold_version='none frozen: written in ledger H-0172 (agree = gap <= 0.05 cycle, chance 0.10)',source='searches/TTS-0197/README.md')
for r in R.itertuples():
    if r.status=='testable':
        run.add(int(r.tic),'hunch.mirror_phase','info',value=('agrees' if r.agree else 'does not agree'),reason=f"phase gap {r.gap:+.3f} cycle between the upside-down and real match at Gaia's period ({r.slice}); H-0172 test only")
    else:
        run.add(int(r.tic),'hunch.mirror_phase','unmeasured',value='',reason=f"{r.status} ({r.slice})")
print(len(run.rows),run.flush())
