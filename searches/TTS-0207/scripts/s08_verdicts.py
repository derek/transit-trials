"""One verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts)."""
import sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
G = json.load(open('data/gates_v10.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows127-142', threshold_version='periodic_gates_v10',
             code_version='searches/TTS-0207/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0207')
for tic, d in N.items():
    if d['status'] != 'measured':
        run.add(tic, 'search.screened', 'unmeasured', reason=d['status'][:200]); continue
    run.add(tic, 'search.screened', 'pass', value=d['span_d'], threshold='light curve exists', reason=f"{d['source']} {d['span_d']} d")
    sid = f"P={d['gaiaP']}d (Gaia)"
    dip = d['fold_at_gaia_real'] >= 7 and d['fold_at_gaia_real'] > 2 * d['fold_at_gaia_inverted']
    run.add(tic, 'novelty.ephem_match', 'pass' if dip else 'fail', value=d['fold_at_gaia_real'],
            threshold='fold S/N >= 7 and > 2x upside down', signal_id=sid, reason=f"upside down {d['fold_at_gaia_inverted']}")
    run.add(tic, 'search.injection_recovery', 'pass' if d['fake_found'] else 'fail', value=int(d['fake_found']),
            threshold='2000 ppm 3.3 d fake recovered', signal_id='fake P=3.3d')
    run.add(tic, 'search.null_flip', 'pass', value=d['fold_at_gaia_inverted'], threshold='upside-down fold recorded', signal_id=sid)
for g in G:
    if g.get('invert') or 'peak' not in g: continue
    P = g['peak']['P']; sid = f'P={P:.4f}d'
    for o in g['outcomes']:
        test = {'G1_sec': 'vet.secondary', 'G1_oot': 'vet.oot_chi2', 'G3_size': 'vet.size', 'G1_seasons': 'vet.season_snr'}.get(o[0])
        if test and o[1] in ('pass', 'fail', 'unmeasured'):
            run.add(g['tic'], test, o[1], value=o[2] if o[1] != 'unmeasured' else None, threshold=o[3], signal_id=sid)
V = {331695337: ('unmeasured', 'P=1.7864d', 'dips at Gaia period (fold S/N 17.0 vs 3.3), ~1,550 ppm every 1.7864 d, odd/even 0.1 sigma, no half-cycle dip (0+-75 ppm); passes every v10 cheap test and deep_tests_v9 density, LEO-Vetter and hold-out (TESScut photometry); pixel test unmeasured (image registration failed in all 4 sectors), TRICERATOPS see fpp row; literature: no papers, SIMBAD not reached'),
     431909928: ('fail', 'P=3.9576d', 'dips at Gaia period (fold S/N 29.4 vs 3.3), ~1.1%, odd/even 0.6 sigma, no half-cycle dip; fails only G3_size (12.2 Earth radii): giant-sized lead, never a pass'),
     125604205: ('fail', 'P=2.4158d', 'dips at Gaia period (fold S/N 21.8 vs 2.4), ~1.0%, odd/even 0.5 sigma, no half-cycle dip; fails only G3_size (17.7 Earth radii on a 1.57 solar-radius star): giant-sized lead, never a pass'),
     358681723: ('fail', 'P=3.1938d', 'dips at Gaia period (fold S/N 11.7 vs 3.1), ~6,000 ppm; fails G1_oot (3.6 vs 3), G1_seasons and G3_size (12.3)'),
     470889000: ('fail', 'P=1.1168d', 'dips at Gaia period 2.2345 d (fold S/N 19.7 vs 2.1), ~5,200 ppm; DIPLO search prefers half that period (1.117 d) where it fails G1_sec (6.9 sigma), G1_oot and G3_size (12.2): period unclear, pair-like'),
     203009377: ('fail', 'P=2.8948d', 'fold rule met (8.8 vs 1.7) but the same depth appears at every phase tried (half-cycle 8.5 sigma) and G1_oot 37-50: star brightness varies, not a transit-like dip'),
     363521978: ('fail', 'P=4.5198d', 'no dip at Gaia period by the fold rule (4.3), but the search finds 4.5198 d (half of Gaia 9.04 d, SDE 24.7), already on a published list at 4.5168 d (known.for_star): not new'),
     192311174: ('fail', 'P=1.1433d', 'search peak at Gaia period 1.1433 d (SDE 20.9) but the fold (8.2) is not twice the upside-down fold (4.2): below the rule, not followed up')}
for tic, d in N.items():
    if d['status'] != 'measured': run.add(tic, 'verdict', 'unmeasured', reason='no light curve'); continue
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
run.add(331695337, 'pixel.host', 'unmeasured', reason='DIPLO pixels.run (deep_tests_v9): no sector usable, image registration failed in all 4 TESScut sectors (15, 41, 55, 82); never a pass', signal_id='P=1.7864d')
import os
TRI = os.environ.get('TRI', 'not finished inside the hourly time box; queued in the ledger; never a pass')
run.add(331695337, 'fpp.triceratops', os.environ.get('TRI_OUTCOME', 'unmeasured'), reason=TRI, signal_id='P=1.7864d')
# deep_tests_v9 steps that finished for TIC 331695337 (data/deep_331695337.jsonl)
for st in map(json.loads, open('data/deep_331695337.jsonl')):
    for c in st.get('checks', []):
        if c['test'] in ('stellar.density_match', 'vet.leo', 'shape.radius_ratio') and c['outcome'] in ('pass', 'fail', 'unmeasured'):
            run.add(331695337, c['test'], c['outcome'], value=c['value'] if isinstance(c['value'], (int, float)) else None, reason=str(c['reason'])[:200], signal_id='P=1.7864d')
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
