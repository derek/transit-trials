import sys,os,pandas as pd
sys.path.insert(0,'/mnt/project-files/shared-data')
import verdicts as vd
R=pd.read_csv('/home/user/transit-trials/searches/TTS-0184/data/classes.csv')
run=vd.Run(sample='tts0184-h0166-speed-only-variability',code_version=os.environ.get('CODE_VERSION',''),threshold_version='none frozen: catalogue share; control = matched TIC stars (searches/TTS-0184/data/control.csv)',source='searches/TTS-0184/README.md')
for r in R[R.grp=='sample'].itertuples():
    run.add(int(r.tic),'catalogue.variability_class','info',value=('pulsator/rotator' if r.listed_pr else ('eclipsing' if r.listed_ecl else 'none listed')),reason=f"VSX types: {r.vsx}; Gaia class: {r.gaia_cls if isinstance(r.gaia_cls,str) else ''}. H-0166 test; control stars are not recorded")
print(len(run.rows),run.flush())
