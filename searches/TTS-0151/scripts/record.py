"""One verdicts row per case for stellar.gaia_dr4_radius (info only), from data/b6_result.csv.
Usage: CODE_VERSION='<sha> claude-opus-5-5 searches/TTS-0151/scripts/analyse.py' python3 record.py data/b6_result.csv"""
import os, sys, csv
import pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
here = os.path.dirname(os.path.abspath(__file__))
ids = {r['number']: r for r in csv.DictReader(open(os.path.join(here, '..', '..', 'TTS-0148', 'data', 'dr4_ids.csv')))}
m = pd.read_csv(sys.argv[1], dtype={'dr4_source_id': str})
run = vd.Run(sample='gaia-dr4-star-sizes-cases', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='info only; flag rule >10% and >3x DR4 half-range (adapted from calibration/star_params_v1.yaml)',
             source='searches/TTS-0151/README.md')
for _, r in m.iterrows():
    i = ids[r.number]
    why = f"{r.code_name}: DR4 FLAME {r.rstar_dr4:.3f} ({r.rstar_dr4_lo:.3f}-{r.rstar_dr4_hi:.3f}) Rsun"
    if pd.notna(r.rstar_case):
        why += f" vs {r.rstar_case:.3f} the case uses (ratio {r.ratio:.3f}, {r.nsig_dr4:.1f}x DR4 half-range)"
        if pd.notna(r.rp_case_re):
            why += f"; planet size {r.rp_case_re:.2f} -> {r.rp_dr4_re:.2f} Earth radii at the same dip depth"
        why += '; flagged' if r.flag == True else '; not flagged'
    else:
        why += '; the case quotes no star size, nothing to compare'
    if isinstance(r.dr4_caution, str) and r.dr4_caution:
        why += f"; DR4 caution: {r.dr4_caution}"
    run.add(i['id'], 'stellar.gaia_dr4_radius', 'info', value=round(float(r.rstar_dr4), 4),
            threshold='flag if >10% and >3x DR4 half-range', gaia_dr3=i['dr3_source_id'], signal_id=r.number, reason=why)
print(len(m), 'rows ->', run.flush())
