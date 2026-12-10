"""TTS-0297: one verdicts row per star: search.screened (info = measured, no dip; unmeasured = no survey data/too coarse)."""
import sys, pandas as pd; sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
R = pd.read_csv('data/ztf_result.csv')
run = vd.Run('tts0297-gaia-3dip-ztf', code_version='diplo 0.17.2 (newest official, a58856f); claude-sonnet-5-5; own ZTF fold (no DIPLO gate)', source='searches/TTS-0297', data_kind='real')
for _, r in R.iterrows():
    if r.verdict == 'unmeasured': run.add(int(r.tic), 'search.screened', 'unmeasured', reason=str(r.note))
    else: run.add(int(r.tic), 'search.screened', 'info', value=float(r.dip_at_gaia_sigma), reason=f'ZTF: {r.verdict}; dip at Gaia rhythm {r.dip_at_gaia_sigma:.1f} sigma, free-search S/N {r.free_snr:.1f}')
print(run.flush())
