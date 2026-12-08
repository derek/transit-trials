"""One verdicts row per test for TIC 106734003 (shared table). Quick tests from DIPLO's results.json, deep tests from s01, and the hand
checks (hand pixel test, TRICERATOPS, Gaia speeds, wobble limit) as their own labelled rows. Run from the repo root."""
import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
TIC = 106734003; sid = 'P=8.1434d'
run = vd.Run(sample='tic106734003-full-vet-tts0248', threshold_version='periodic_gates_v11;deep_tests_v14;giant_gates_v3',
             code_version='searches/TTS-0248/scripts;diplo=0.14.0;model=claude-sonnet-5-5', source='searches/TTS-0248')
R = json.load(open('searches/TTS-0248/data/diplo_given/results.json'))
SKIPPED = []
oc = {'pass': 'pass', 'fail': 'fail', 'unmeasured': 'unmeasured', 'info': None}
def add(test, outcome, value, thr, reason, label=''):
    if outcome in ('info', None): return
    try: run.add(TIC, test, outcome, value=value if isinstance(value, (int, float)) else None, threshold=str(thr)[:120], signal_id=sid, reason=(label + str(reason))[:300])
    except ValueError: SKIPPED.append(test)      # a test name the verdicts table does not list (never edited by hand): left out, named in the log
for c in R['signals'][0]['checks']: add(c['test'], c['outcome'], c['value'], c['cut'], c['reason'])
D = json.load(open('searches/TTS-0248/data/deep_pixel_lc.json'))
for c in D['checks']: add(c['test'], c['outcome'], c['value'], c['cut'], c['reason'])
H = json.load(open('searches/TTS-0248/data/pixels_hand_scene230.json'))['checks']['pixel.host']
add('pixel.host', H['outcome'], H['value'], H['cut'], H['reason'], 'HAND variant (scene 230 arcsec, not the frozen test): ')
for v, lab in (('frozen', 'as shipped: '), ('hand230', 'with the hand-widened pixel scene: ')):
    T = json.load(open(f'searches/TTS-0248/data/triceratops/tri_{v}.json'))
    ok = T.get('measured'); fpp = T.get('FPP')
    out = 'unmeasured' if not ok else ('pass' if fpp < 0.015 and T['NFPP'] < 0.001 else 'fail')
    run.add(TIC, 'fpp.triceratops', out, value=fpp, threshold='mean FPP < 0.015 and NFPP < 0.001', signal_id=sid, reason=lab + T['why'][:250])
run.add(TIC, 'verdict', 'fail', signal_id=sid, reason='Unconfirmed signal, already on T16 (Roth+2026): real dip (S/N 48, 21 dips) but fails flatness (5.4 vs 3) and score below chance level; TRICERATOPS FPP 2.2% as shipped, 1.6% with hand pixel scene, both above 1.5%')
run.flush(); print('ok; test names not in the table:', sorted(set(SKIPPED)))
