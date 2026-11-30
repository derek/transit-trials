import sys, glob, pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data'); import verdicts as vd
O=pd.read_csv('oot_signals.csv'); O=O[(O.oot=='fail')&O.others_fail.isna()&O.others_unm.isna()&~O.source.fillna('').str.contains('heartbeat|TTS-0057|vetting-tests')]
done=set()
for f in glob.glob('/mnt/project-files/shared-data/verdicts/supersede/2026-11-30_*.csv'):
    d=pd.read_csv(f)
    for r in d.itertuples():
        if 'TTS-0088' in str(r.by): done.add((r.run_id, str(r.star_id)))
note=('flatness gate G1_oot replaced (periodic_gates_v7, PR #250); signal re-measured and judged again in runs '
      '2026-11-30_revet-flatness-v7_77b298 (real), _d53030 (upside-down), 2026-11-30_revet-flatness-v7-legacy_6b27e0 (real), _ac48f0 (upside-down) (searches/TTS-0088)')
n=0
for run_id,tic in sorted(set(zip(O.run_id,O.tic))):
    if (run_id, f'TIC {int(tic)}') in done: continue
    vd.supersede(note, run_id=run_id, test='vet.oot_chi2', by='claude-opus-5-5 (TTS-0088)', star=int(tic)); n+=1
print('wrote', n, 'already', len(done))
