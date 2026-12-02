"""Verdict rows for TTS-0158 (HD 78082 = TIC 401789773 = Gaia DR4 5324213984677157760): real and upside-down."""
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = json.load(open(os.path.join(HERE, '../numbers.json')))
sha = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True, cwd=ROOT).stdout.strip()
CV = f'TTS-0158 prewhiten+planted+edges@{sha};diplo=0.4.0;model=' + os.environ.get('TT_MODEL', 'claude-opus-5-5')
TV = 'own null per method (box SES with dip-safe sine removal; two-edge test); bd prereg transit_check needs windows <= 30 d'
TIC = 401789773; G = 5324213984677157760
for dk in ('real', 'inverted'):
    run = vd.Run(sample='gaia-dr4-wobble-transit-hd78082', code_version=CV, threshold_version=TV, data_kind=dk, source='searches/TTS-0158')
    run.add(TIC, 'search.screened', 'pass', value=8, reason='TESS-SPOC FFI sectors 8,9,35,36,62,63 + QLP 89,90', gaia_dr3=G)
    run.add(TIC, 'bd.transit_window', 'unmeasured', reason='frozen prereg drops windows wider than 30 d; Gaia DR4 timing windows here are 177-276 d (independent element errors)', gaia_dr3=G)
    if dk == 'real':
        b = N['boxsearch_spoc']; q = N['boxsearch_qlp89-90']
        run.add(TIC, 'search.ses', 'fail', value=b['top_real'][0][3], threshold=f"> {b['null_max_ses']} (own null) AND transit-shaped",
                reason='5 events above the null in S36/62/63 are overshoots of the 1.9-d spin model inside masked stretches; none has sharp edges', signal_id='box-spoc')
        run.add(TIC, 'search.ses', 'fail', value=q['top_real'][0][3], threshold=f"> {q['null_max_ses']} (own null) AND transit-shaped",
                reason='QLP S89 t=3733.40: starts at a data gap with a pointing jump, slow ramp then step, 0.08% vs ~0.7% expected; QLP detrending edge artefact', signal_id='box-qlp-t=3733.40')
        run.add(TIC, 'single.symmetry', 'fail', value=N['edge_spoc']['top_real'][0][0], threshold=f"> {N['edge_spoc']['null_max_ppm']} ppm both edges (own null)",
                reason='all top two-edge events are the 1.9-d spin troughs in sector 9 (repeat every 1.9 d; a 167-d orbit gives one dip)', signal_id='edges-spoc')
        run.add(TIC, 'verdict', 'fail', reason='no transit of the Gaia DR4 companion (~19 MJ, P 167 d) in TESS; TESS would have seen one in ~80% of allowed timings; transit chance falls from ~7% to ~2%', gaia_dr3=G)
    else:
        run.add(TIC, 'search.ses', 'fail', value=N['boxsearch_spoc']['null_max_ses'], threshold='upside-down max sets the cutoff', signal_id='box-spoc')
        run.add(TIC, 'search.ses', 'fail', value=N['boxsearch_qlp89-90']['null_max_ses'], threshold='upside-down max sets the cutoff', signal_id='box-qlp')
    run.flush(); print(dk, run.run_id)
