# Writes the fixed-period noise test (null.prereg, 28 Nov 2026) for TIC 4206066 to the shared verdicts table.
# The test was prompted by this star (motivated_by in calibration/prereg_null_v1.yaml): no verdict moves on it
# until data newer than the rule (Sector 110 2-minute light curve) agrees.
import sys, os, json; sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
here = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(here, '..', 'data', 'prereg', 'prereg_null.json')))
model = os.environ['TT_MODEL']
run = vd.Run(sample='external-zenodo', code_version=f'tools/transit/prereg.py + TTS-0010/scripts/prereg_null.py;model={model}',
             threshold_version='prereg_null_v1')
sig = {'TIC 4206066 3.18 d': 'P=3.182785d', 'TIC 4206066 11.13 d': 'P=11.13274d'}
for name, r in d['results'].items():
    run.add(4206066, 'null.prereg', r['outcome'], signal_id=sig[name], value=round(r['value'], 2),
            threshold='> %.2f (max of %d fake dips) and >= 3' % (r['extra']['null_max'], r['extra']['n_null']),
            reason=r['reason'] + '; prompted by this star, no verdict change until the Sector 110 2-minute data agrees')
run.flush()
print("run_id", run.run_id)
