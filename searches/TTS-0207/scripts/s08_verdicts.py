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
V = {331695337: ('unmeasured', 'P=1.7864d', 'dips at Gaia period (fold S/N 17.0 vs 3.3), ~1,550 ppm every 1.7864 d, odd/even 0.1 sigma, no half-cycle dip (0+-75 ppm); passes every v10 cheap test (TESScut photometry); pixel test unmeasured (no in-dip cutout data), TRICERATOPS unmeasured (time box), SIMBAD unmeasured (both copies down): unconfirmed signal, follow-up queued'),
     431909928: ('fail', 'P=3.9576d', 'dips at Gaia period (fold S/N 29.4 vs 3.3), ~1.07%, odd/even 0.6 sigma, no half-cycle dip; fails only G3_size (12.2 Earth radii): giant-sized lead, never a pass'),
     125604205: ('fail', 'P=2.4158d', 'dips at Gaia period (fold S/N 21.8 vs 2.4), ~1.0%, odd/even 0.5 sigma; fails only G3_size (17.7 Earth radii on a 1.57 solar-radius star): too big for a planet, likely a star pair'),
     358681723: ('fail', 'P=3.1938d', 'dips at Gaia period (fold S/N 11.7 vs 3.1), ~6,400 ppm; fails G1_oot (3.6), G1_seasons, G3_size (12.3)'),
     470889000: ('fail', 'P=2.2346d', 'dips at Gaia period (fold S/N 19.7 vs 2.1), ~5,200 ppm; search prefers half the period (1.117 d) which fails G1_sec, G1_oot, G3_size (12.2); hand half-cycle dip 600+-290 ppm (2.1 sigma): pair-like'),
     203009377: ('fail', 'P=1.4472d', 'fold at Gaia period 8.8 vs 1.7, but equal dips half a cycle later (4,300+-500 ppm, 8.5 sigma): dips every 1.447 d (half Gaia period); fails G0_stat, G1_sec, G1_oot (50), G3_size (11.9)')}
for tic, d in N.items():
    if d['status'] != 'measured': run.add(tic, 'verdict', 'unmeasured', reason='no light curve'); continue
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
for tic, sid in ((331695337, 'P=1.7864d'),):
    for t in ('pixel.host', 'fpp.triceratops'): run.add(tic, t, 'unmeasured', reason=('pixel step: no sector with in-transit cutout data' if t == 'pixel.host' else 'not finished inside the hourly time box') + '; queued in the ledger; never a pass', signal_id=sid)
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
