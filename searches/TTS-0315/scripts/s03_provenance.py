import glob, sys
sys.path.insert(0, '../../tools')
import provenance
provenance.write('.', inputs=sorted(glob.glob('data/*.json')), calibration=[], model='claude-sonnet-5-5',
                 extra={'archive': 'MAST TESScut via lccache; Gaia via DIPLO (ESA/Heidelberg copies)', 'cutoffs': 'deep_tests_v17 (DIPLO 0.20.1, frozen)',
                        'command': ['scripts/s01_pixels.py TIC deep_tests_v17.yaml', 'scripts/s02_verdicts.py']})
