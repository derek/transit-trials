import sys, json
sys.path.insert(0, '/mnt/project-files/shared-data'); import verdicts as vd
cr = json.load(open('searches/TTS-0312/data/crowding.json')); ap = json.load(open('searches/TTS-0312/data/aperture.json'))
run = vd.Run(sample='Q-0124-giant-trend-aperture', code_version='diplo 0.20.1 (hunt) / crowd.py,aperture.py / claude-sonnet-5-5')
why = {'230088370': 'SPOC depth falls 15% (5733 to 4915 ppm) but own 3x3 photometry does not (5751 to 5805): SPOC-only, probably processing; not a trend',
       '277447970': 'own 3x3 depth +7% (4127 to 4426 ppm), inside the planted-dip control spread (-17% to +27%): not distinguishable from noise',
       '196201652': 'own 3x3 depth +37% (673 to 925 ppm), inside the planted-dip control spread (up to +31%): not distinguishable from noise',
       '387259626': 'SPOC trend 4.1 sigma falls to 1.7 sigma after undoing crowding correction; own 3x3 +2%: no trend'}
for tic, v in cr.items():
    run.add(int(tic), 'transit.trend', 'unmeasured' if tic in ('277447970', '196201652') else 'info', value=v['depth_slope'][2],
            reason=why[tic], signal_id=v['toi'])
run.flush()
