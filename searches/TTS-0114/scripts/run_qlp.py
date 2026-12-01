"""TIC 358943696.01 (Exoplanet Watch campaign candidate): DIPLO 0.1.0 run on QLP light curves.

DIPLO 0.1.0 reads NASA SPOC light curves only, and this star has none: MAST holds only MIT QLP full-frame
light curves (Sectors 17, 57, 84). This script runs the unchanged DIPLO 0.1.0 single-star run
(transit.cli.run, deep_tests_v8, TRICERATOPS on survivors) with one difference: transit.data.load reads
lccache source 'qlp' instead of 'tess-spoc'. Everything else (search, upside-down cutoff, gates, pixels,
LEO-Vetter, TRICERATOPS) is the pinned code.

    python searches/TTS-0114/scripts/run_qlp.py OUTDIR
"""
import sys
from transit import data, cli

_load = data.load


import os, runpy
load_qlp = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qlp_load.py'))['load_qlp']

data.load = load_qlp
out = sys.argv[1]
cli.run(358943696, period=13.5627337, out=out, argv=['--period', '13.5627337', '(QLP light curves)'])
