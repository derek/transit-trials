"""One verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts)."""
import sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
G = json.load(open('data/gates_v10.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows95-110', threshold_version='periodic_gates_v10',
             code_version='searches/TTS-0204/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0204')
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
V = {339045240: ('fail', 'P=3.4371d', 'dips at Gaia period (fold S/N 17.7 vs 5.0 upside down), ~0.7-0.8% every 3.437 d; passes every v10 test except G3_size (14.4 vs 8); pixel host pass; LEO pass; hold-out seen again; DIPLO deep_tests_v9 fails stellar.density_match (4.8 sigma) using DIPLO radius 0.77 Rsun while Gaia FLAME says 1.30 and TIC 1.46 (flagged stellar.gaia_radius); with the TIC size the density would fall inside the allowed range: unconfirmed signal (giant-sized), not a candidate; TRICERATOPS skipped by DIPLO (already ruled out)'),
     114150604: ('fail', 'P=1.1328d', 'dips at Gaia period (fold S/N 19.0 vs 4.5), ~1.2% every 1.133 d, odd/even 0.0 sigma; passes every v10 test except G3_size (18.4 vs 8; strongest peak row marked dup_of an equal-period row); pixel host pass; LEO pass; hold-out not decisive; fails stellar.density_match (3.3 sigma) with DIPLO radius 1.04 vs FLAME 1.49 / TIC 1.54: unconfirmed signal (giant-sized), not a candidate; TRICERATOPS skipped (already ruled out)'),
     54788537: ('fail', 'P=2.7124d', 'dips at Gaia period (fold S/N 12.1 vs 3.7), ~0.8%; passes v10 except G3_size (16.0); hand odd/even 3.0 sigma (10,320 vs 6,381 ppm) suggests a star pair at 5.42 d; equally bright TIC neighbour 19.6 arcsec away; pixel host pass but LEO-Vetter false alarm (FA=True), hold-out missing (S/N 0.8 vs 7.5 expected), density fail: ruled out'),
     365662265: ('fail', 'P=5.6371d', 'dips at Gaia period (fold S/N 16.6 vs 7.4), ~0.6%; already on T16 (Roth+2026, 5.6344 d): fails G0b_known and G3_size (9.5); upside-down search also peaks at the same period (SDE 12.7) and a -900 ppm half-cycle bump: not new'),
     145460365: ('fail', 'P=4.5918d', 'no dip at Gaia period (3.4); 4.592 d = 3x Gaia period (fold S/N 9.3 vs 2.9) and on T16 (Roth+2026, 4.5905 d); fails G0_stat, G0b_known, G1_oot, G3_size (24.9): not new'),
     295301665: ('fail', 'P=8.0045d', 'strong 8.005 d signal also in the upside-down search (SDE 15.4): star variability; no dip at Gaia period (3.0)'),
     469164601: ('fail', 'P=14.998d', 'top peak at the 15 d search edge (long-term trend); no dip at Gaia period (2.0)')}
for tic, d in N.items():
    if d['status'] != 'measured': run.add(tic, 'verdict', 'unmeasured', reason='no light curve'); continue
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
for tic, sid in ((339045240, 'P=3.4371d'), (114150604, 'P=1.1328d'), (54788537, 'P=2.7124d')):
    for l in open(f'data/deep_{tic}.jsonl'):
        for ch in json.loads(l).get('checks', []):
            if ch['test'] in ('stellar.density_match', 'pixel.host', 'vet.leo', 'shape.radius_ratio') and ch['outcome'] in ('pass', 'fail', 'unmeasured'):
                run.add(tic, ch['test'], ch['outcome'], value=ch['value'] if ch['outcome'] != 'unmeasured' else None, threshold=str(ch.get('cut', ''))[:100], reason=str(ch['reason'])[:200], signal_id=sid)
    run.add(tic, 'fpp.triceratops', 'unmeasured', reason='skipped by DIPLO deep_periodic: already ruled out by the density test (radius in doubt); never a pass', signal_id=sid)
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
