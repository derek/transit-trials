import sys, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = pd.read_csv('searches/TTS-0266/data/widewin_summary.csv')
run = vd.Run(sample='tts0266-h0197-widewin', code_version='diplo-0.17.0;widewin.py;model=claude-sonnet-5-5',
             threshold_version='periodic_gates_v11 search cuts; bar in hunts/hunches/H-0197.md', source='searches/TTS-0266/README.md')
for tic, g in D[D.setting == 'win3x'].groupby('tic'):
    inv = bool(g[g.inv].matched.iloc[0]); real = bool(g[~g.inv].matched.iloc[0])
    run.add(int(tic), 'hunch.mirror_phase', 'info', value=('upside-down match stays' if inv else 'upside-down match gone') + ('; real stays' if real else '; real lost'),
            reason='3x flattening window vs default; H-0197 test only')
print(len(run.rows), run.flush())
