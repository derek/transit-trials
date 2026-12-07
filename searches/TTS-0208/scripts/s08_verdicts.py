"""One verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts)."""
import sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
G = json.load(open('data/gates_v10.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows143-160', threshold_version='periodic_gates_v10',
             code_version='searches/TTS-0208/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0208')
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
V = {332506555: ('fail', 'P=1.9579d', 'dips at Gaia period (fold S/N 17.4 vs 4.9), ~1,100-1,200 ppm in the search light curve, odd/even 1.4 sigma, no half-cycle dip; passes every v10 cheap test on that depth (3.4 Earth radii) and deep_tests_v9 density, pixel host and LEO-Vetter. But the search aperture (brightest of the central 3x3 pixels) sat off the target toward a 7x brighter star 41 arcsec away: a 1-pixel aperture placed on the target by the image WCS shows a 15,000 ppm dip (21 sigma) and the neighbour pixel none (0.3 sigma) (data/neighbour_332506555.json), matching Gaia own 27 mmag. Undiluted depth implies about 11-15 Earth radii: giant-sized lead, never a pass'),
     28638278: ('fail', 'P=1.8219d', 'dips at Gaia period (fold S/N 27.7 vs 2.1), ~1.0%, odd/even 0.0 sigma, no half-cycle dip; fails only G3_size (10.4 Earth radii): giant-sized lead, never a pass'),
     91033313: ('fail', 'P=3.0161d', 'dips at Gaia period (fold S/N 32.0 vs 3.2), ~1.25%, odd/even 1.4 sigma, no half-cycle dip; fails only G3_size (14.3 Earth radii): giant-sized lead, never a pass'),
     152368325: ('fail', 'P=2.7701d', 'dips at Gaia period (fold S/N 38.1 vs 4.2), ~1.35%, odd/even 1.8 sigma (3.0 on a neighbouring peak), no half-cycle dip; fails G3_size (13.0 Earth radii): giant-sized lead; named in Binnenfeld+2026 (Gaia DR4 transit candidates)'),
     293809890: ('fail', 'P=2.1134d', 'dips at Gaia period (fold S/N 24.2 vs 3.3), ~1.0%, odd/even 1.4 sigma, no half-cycle dip; fails only G3_size (14.7 Earth radii): giant-sized lead, never a pass'),
     367168585: ('fail', 'P=1.3032d', 'dips at Gaia period (fold S/N 9.4 vs 3.0), ~0.85%, odd/even 1.1 sigma, no half-cycle dip; fails only G3_size (11.8 Earth radii): giant-sized lead, never a pass'),
     39465912: ('fail', 'P=6.8764d', 'dips at Gaia period (fold S/N 12.0 vs 3.1), ~0.5-0.65%; odd and even dips differ 3.2 sigma (6,720 vs 4,050 ppm): pair-like at twice the period; fails G3_size (10.6)')}
for tic, d in N.items():
    if d['status'] != 'measured': run.add(tic, 'verdict', 'unmeasured', reason='no light curve'); continue
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
import os
TRI = os.environ.get('TRI', 'stopped before a result: the undiluted dip is giant-sized (see verdict row), so TRICERATOPS on the diluted 1,100 ppm depth would not answer the question; never a pass')
run.add(332506555, 'fpp.triceratops', os.environ.get('TRI_OUTCOME', 'unmeasured'), reason=TRI, signal_id='P=1.9579d')
# deep_tests_v9 steps that finished for TIC 332506555 (data/deep_332506555.jsonl)
for st in map(json.loads, open('data/deep_332506555.jsonl')):
    for c in st.get('checks', []):
        if c['test'] in ('stellar.density_match', 'vet.leo', 'shape.radius_ratio', 'pixel.host') and c['outcome'] in ('pass', 'fail', 'unmeasured'):
            run.add(332506555, c['test'], c['outcome'], value=c['value'] if isinstance(c['value'], (int, float)) else None, reason=str(c['reason'])[:200], signal_id='P=1.9579d')
run.add(332506555, 'vet.leo', 'pass', value=17.84, reason='LEO-Vetter FA=False FP=False (logs/s11_332506555.log; on the diluted search light curve)', signal_id='P=1.9579d')
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
