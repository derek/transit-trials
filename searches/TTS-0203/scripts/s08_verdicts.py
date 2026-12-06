"""One verdicts row per star and test (shared table, /mnt/project-files/shared-data/verdicts)."""
import sys, json, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
N = {d['tic']: d for d in json.load(open('data/numbers.json'))}
G = json.load(open('data/gates_v10.json'))
run = vd.Run(sample='gaia-dr4-troi-unlisted-rows79-94', threshold_version='periodic_gates_v10',
             code_version='searches/TTS-0203/scripts;diplo=0.8.0;model=claude-opus-5-5', source='searches/TTS-0203')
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
V = {41203815: ('fail', 'P=11.8405d', 'dips at Gaia period (fold S/N 14.0 vs 3.6 upside down), ~1.4% deep every 11.84 d on a 1.16 Rsun F star (Gaia: 11.8427 d, 19 mmag); passes every v10 test except G3_size (15.7 vs 8, giant-sized); DIPLO marks the peak dup_of its 0.40 d wave (likely the equally bright DSCT/GDOR neighbour 8 arcsec away, VSX); on no TOI/CTOI/TCE/T16 list, no TESS-SPOC FFI report, no EB list: unconfirmed signal (giant-sized lead); pixel test and TRICERATOPS unmeasured, follow-up queued'),
     323979120: ('fail', 'P=2.1252d', 'dips at Gaia period (fold S/N 51.0 vs 3.5), ~0.9% deep, odd/even 0.8 sigma; already on a published TESS list (T16 Roth+2026, P=2.1251 d): not new; fails v10 G0b_known, G1_sec (3.3 sigma) and G3_size (17.2 vs 8): unconfirmed signal, known elsewhere'),
     300574106: ('fail', 'P=2.2465d', 'search finds Gaia period (SDE 62) but direct box fold at Gaia duration is weak (2.9 vs 5.3 upside down): not counted as a dip; fails G3_size (14.6 vs 8); likely star variability'),
     76845107: ('fail', 'P=6.7384d', 'strong 6.738 d signal (1.5x Gaia P) also in the upside-down search (6.738 d SDE 18.9): variability; fails G1_sec, G1_oot, G3_size'),
     186621049: ('fail', 'P=6.4569d', '6.457 d signal near 3x Gaia P from one season, fails G1_oot, G2_ntr, G3_size (123); fold at Gaia P not significant'),
     749671: ('fail', 'P=2.2957d', '2.296 d signal (not a simple ratio of Gaia P) fails G1_oot (3.9) and G3_size (17.3); no dip at Gaia period')}
for tic, d in N.items():
    if d['status'] != 'measured': run.add(tic, 'verdict', 'unmeasured', reason='no light curve'); continue
    if tic in V: run.add(tic, 'verdict', V[tic][0], reason=V[tic][2], signal_id=V[tic][1])
    else: run.add(tic, 'verdict', 'fail', reason='no dip at Gaia period or simple ratios', signal_id=f"P={d['gaiaP']}d (Gaia)")
for tic in (41203815,):
    run.add(tic, 'pixel.host', 'unmeasured', reason='not run in the hourly time box; follow-up queued (equal-brightness neighbour 8 arcsec away)', signal_id='P=11.8405d')
    run.add(tic, 'fpp.triceratops', 'unmeasured', reason='not run (~70 min/star, over the time box); follow-up queued; never a pass', signal_id='P=11.8405d')
run.flush(); print('ok', run.run_id if hasattr(run, 'run_id') else '')
