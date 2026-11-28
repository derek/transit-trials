"""Shared verdicts rows for the real pass of the capped-score experiment: information only (the variant was
not adopted, so no pass/fail). Run once (done 2026-11-28, with capped_search.patch applied; the rows then carried the folder's old name
searches/circumbinary-capped-2026-11-27 as source):  TT_MODEL=<model id> python3 record_info.py"""
import sys, os, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..', '..')
os.environ.setdefault('CBP_OUT', os.path.join(HERE, '..', 'data'))
os.environ['CBP_STAT'] = 'snr_cap'
sys.path.insert(0, os.path.join(ROOT, 'searches', 'TTS-0028', 'scripts'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
import summarize as S

sha = hashlib.sha1(open(os.path.join(ROOT, 'tools', 'transit', 'circumbinary.py'), 'rb').read()).hexdigest()[:10]
run = vd.Run(sample='circumbinary-cvz-ebs-capped-experiment', threshold_version='none (experiment, not adopted)',
             code_version=f"tools/transit/circumbinary.py@sha1:{sha};clip=4;model={os.environ['TT_MODEL']}",
             data_kind='real', source='searches/TTS-0028/capped-experiment-2026-11-28')
for r in S.rows('real'):
    if 'error' in r:
        run.add(r['tic'], 'cbp.corrected_clock', 'unmeasured', reason=r['error']); continue
    q = [p for p in r['peaks'] if S.quality(p)]
    if not q:
        run.add(r['tic'], 'cbp.corrected_clock', 'info', reason='capped-score experiment: no signal passed the per-signal gates'); continue
    b = max(q, key=lambda p: p['snr'])
    run.add(r['tic'], 'cbp.corrected_clock', 'info', value=b['snr'], signal_id='P=%.3fd' % b['P'],
            reason='capped-score experiment (not adopted): capped score, %d passages; null maxima 25.52 (3-4) / 27.92 (5+)' % b['ntr'])
n = len(run.rows)
if '--dry' not in sys.argv:
    run.flush()
print(n, 'rows')
