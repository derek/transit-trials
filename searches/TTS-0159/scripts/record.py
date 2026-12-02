"""Gaia B10 (TTS-0159): verdicts rows for TIC 306247349 and TIC 155486257 from data/*.json.
Usage: CODE_VERSION=... python3 record.py"""
import json, os, sys
sys.path.insert(0, '/mnt/project-files/shared-data')
import verdicts as vd
D = os.path.join(os.path.dirname(__file__), '..', 'data')
f306 = json.load(open(f'{D}/fold306.json')); f155 = json.load(open(f'{D}/fold155.json'))
run = vd.Run(sample='gaia-dr4-b10-period-disagreements', code_version=os.environ.get('CODE_VERSION', ''),
             threshold_version='N6 arithmetic (frozen 2026-11-26) applied by hand; info on non-case stars',
             source='searches/TTS-0159/README.md')
S1 = 306247349
run.add(S1, 'gaia.dr4_id_match', 'info', value=52.1, gaia_dr3='5347227965647133184',
        reason='DR4 5347227965647133184 = DR3 id, dr3_neighbourhood probable_match, 52 mas')
run.add(S1, 'gaia.dr4_in_transit', 'pass', value=0.056, threshold='>=2/3 of TESS depth at >3 sigma',
        gaia_dr3='5347227965647133184', signal_id='TIC306247349.primary',
        reason='3 DR4 G snapshots within 2 min of predicted primary eclipse (TESS P 0.2861678 d, t0 BTJD 2307.37309, '
               'carried back ~8,000 orbits): drops 6.1, 5.2, 5.4% (scatter 0.45%); TESS aperture depth 0.37%')
run.add(S1, 'gaia.dr4_in_transit', 'pass', value=0.070, threshold='>=2/3 of TESS depth at >3 sigma',
        gaia_dr3='5347227965647133184', signal_id='TIC306247349.secondary',
        reason='2 DR4 G snapshots within 4 min of predicted secondary eclipse: drops 5.8, 8.2% (a third at 6 min: 1.9%); TESS 0.26%')
run.add(S1, 'pixel.host', 'pass', gaia_dr3='5347227965647133184',
        reason='Gaia DR4 single-star snapshots of the target itself dim 5-8% at both TESS eclipse times; nearest G<18 star 15.9"')
run.add(S1, 'novelty.gaia_dr4_lists', 'info', value=0.239391, gaia_dr3='5347227965647133184',
        reason='Gaia DR3 vari_eclipsing_binary/VSX period 0.239391 d is wrong: DR4 snapshots fold at TESS 0.2861678 d '
               '(5 of 6 deep snapshots in eclipse) and a Gaia-only scan finds 0.1430838 d = P/2. Not in DR4 '
               'vari_eclipsing_binary on the ARI mirror (2 Dec)')
S2 = 155486257
run.add(S2, 'gaia.dr4_id_match', 'info', value=1.83, gaia_dr3='5694312656607678464',
        reason='DR4 5694312656610691328 (G 13.69) via dr3_neighbourhood probable_match; DR4 also resolves a G 15.90 '
               'companion 0.45" away (5694312656610691200) that DR3 did not list; TIC GAIA column holds DR2 5694312656605517184')
g = f155['gaia']
run.add(S2, 'pixel.host', 'unmeasured', gaia_dr3='5694312656607678464',
        reason='eclipses (TESS QLP 1.64%/0.92%, P 1.190643 d) not on the G 12.77 star 31" away (0.07+-0.04% in 13 '
               'in-eclipse snapshots; would need >2.4%) nor on 5 G 16.1-16.8 stars 21-50" away (<0.4%; would need >20%). '
               'Gaia snapshots of the 0.45" pair itself are blended (scatter 2.3% and 5.4%): which of the two is unmeasured')
run.add(S2, 'pixel.faint_neighbour', 'info', value=1, gaia_dr3='5694312656607678464',
        reason='not excluded: G 16.99 source 0.4" from the G 12.77 star (blended Gaia photometry); also stars G>17 '
               'would need eclipses >40% deep; 0.45" companion G 15.90 is part of the target pair')
print(len(run.rows), 'rows ->', run.flush())
