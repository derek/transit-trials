"""provenance.json for TTS-0210 (tools/provenance.py)."""
import glob, sys
sys.path.insert(0, '../../tools')
import provenance
provenance.write('.', inputs=sorted(glob.glob('data/*.json') + glob.glob('data/*.csv') + glob.glob('data/*.jsonl')),
                 calibration=[], model='claude-opus-5-5',
                 extra={'archive': 'Gaia DR3 field via ESA Gaia TAP; TESScut cutouts via MAST TESScut (lccache); TTS-0207 light curve '
                                   '(project folder hourly-searches/outputs/TTS-0207/tesscut_lc); TIC 8.2 via VizieR Harvard; Gaia DR4 '
                                   'transit list via prefilter cache (Heidelberg TAP); Gaia DR3 RV via VizieR Harvard (ESA and Heidelberg TAP down); '
                                   'SIMBAD not reached',
                        'diplo': '0.8.0', 'cutoffs': 'giant_gates_v2, periodic_gates_v8 (search mask), periodic_gates_v10, deep_tests_v10 (DIPLO 0.8.0, frozen)',
                        'command': ['scripts/s01_gaia_field.py', 'scripts/s02_pixels.py', 'scripts/s03_plot_diff.py', 'scripts/s04_locate.py',
                                    'scripts/s05_giant_gates.py', 'scripts/s06_deep.py', 'scripts/s06_deep.py --tri (GitHub Actions)',
                                    '../../tools/prefilter.py data/stars.csv --out data', 'scripts/s07_numbers.py', 'scripts/s08_verdicts.py']})
