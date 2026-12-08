"""One verdicts row per measured test for TIC 382619547 (P=0.8138 d). Run from the repo root."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
TIC = 382619547; sid = 'P=0.8138d'
run = vd.Run(sample='tic382619547-spoc-tce-followup-tts0250', threshold_version='periodic_gates_v11;deep_tests_v15;giant_gates_v3;pixel_lightcurve_v1',
             code_version='searches/TTS-0250/scripts;diplo=0.15.0;model=claude-sonnet-5-5', source='searches/TTS-0250')
R = json.load(open('searches/TTS-0250/data/diplo_given/results.json'))
SKIPPED = []
def walk(o):
    if isinstance(o, dict):
        if 'test' in o and 'outcome' in o: yield o
        else:
            for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
for c in walk(R):
    if c['outcome'] not in ('pass', 'fail', 'unmeasured'): continue
    try: run.add(TIC, c['test'], c['outcome'], value=c['value'] if isinstance(c['value'], (int, float)) else None, threshold=str(c['cut'])[:120], signal_id=sid, reason=str(c['reason'])[:300])
    except ValueError: SKIPPED.append(c['test'])
run.add(TIC, 'verdict', 'fail', signal_id=sid, reason='Ruled out: the 0.8138 d dip is on Gaia DR3 6054414809357211904 (G 15.1, 38.7 arcsec away), a Gaia eclipsing binary at 1.62757 d (2x the period); NASA TCE, ExoMiner++ label FP')
run.flush(); print('ok; test names not in the table:', sorted(set(SKIPPED)))
