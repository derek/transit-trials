"""Step 3: verdicts rows for GJ 82 (TIC 445501347), from ../data/numbers.json and gj82_dr4_tables.json.
Usage: CODE_VERSION='<sha> claude-opus-5-5 searches/TTS-0156/scripts/analyse.py' python3 record.py"""
import os, sys, json
import pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data') + '/'
n = json.load(open(D + 'numbers.json')); t = json.load(open(D + 'gj82_dr4_tables.json'))
nb = pd.read_csv(D + 'gj82_dr3_neighbourhood.csv').iloc[0]
TIC, DR3 = 445501347, 505516521175942784
run = vd.Run(sample='gj82-dr4-companion-check', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='info only; gaia.dr4_ruwe <= 1.4 (literature)', source='searches/TTS-0156/README.md')
sig = 'Destriez+2026 GP cand (arXiv:2610.31006)'
run.add(TIC, 'gaia.dr4_id_match', 'info', value=round(float(nb.angular_distance) * 1000, 1), threshold='', gaia_dr3=DR3, signal_id=sig,
        reason=f"dr3_neighbourhood probable_match: DR4 {t['dr4_source_id']} (id changed from DR3), {nb.angular_distance * 1000:.0f} mas")
g = n['gj82']; c = n['comparison']
run.add(TIC, 'gaia.dr4_ruwe', 'pass', value=g['ruwe_4'], threshold='<= 1.4 (literature)', gaia_dr3=DR3, signal_id=sig,
        reason=(f"DR4 RUWE {g['ruwe_4']:.3f} (DR3 {g['ruwe_3']:.3f}); higher than {n['share_lower_ruwe4_all'][0]*100:.0f}% of "
                f"{c['n_matched']} stars within 1 mag in the same sky patch ({n['share_lower_ruwe4_red'][0]*100:.0f}% of the "
                f"{n['share_lower_ruwe4_red'][4]} red ones); DR3-to-DR4 proper-motion change S/N {g['snr_cal']:.1f} after calibrating on the "
                f"same stars ({n['share_pm_change_at_least_gj82'][0]*100:.0f}% change as much)"))
found = [k for k, v in t['rows_per_table'].items() if v and k not in ('GaiaSource', 'AllSourceAstrometry')]
run.add(TIC, 'gaia.dr4_nss', 'info', value='none' if not found else ';'.join(found), threshold='per case prediction', gaia_dr3=DR3, signal_id=sig,
        reason=('no DR4 orbit, acceleration, multiple-orbit, spectroscopic, resolved-pair or Gaia exoplanet-candidate row'
                if not found else 'rows in ' + ', '.join(found)))
print(run.flush())
