"""VizieR (Harvard copy, asu-tsv) cone checks used by hand in TTS-0174 (4 Dec 2026): TESS Ten Thousand vetted eclipsing
binaries (J/ApJS/279/50/table3), its unvetted target list (table2), ATLAS variables (J/AJ/156/241), Gaia DR3 SB1 orbits (I/357/tbosb1).
Usage: python viz_checks.py TIC CATALOGUE   (run from the folder holding sample.csv; 3" cone at the DR4 position moved back to J2000)."""
import sys, requests, pandas as pd, numpy as np
tic, cat = int(sys.argv[1]), sys.argv[2]
row = pd.read_csv('sample.csv').set_index('tic').loc[tic]
dec = row.dec + row.pmdec * (-17.5) / 3.6e6; ra = row.ra + row.pmra * (-17.5) / 3.6e6 / np.cos(np.radians(row.dec))
t = requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', params={'-source': cat, '-c': f'{ra:.6f} {dec:.6f}', '-c.rs': 3, '-out.all': 1, '-out.max': 3}, timeout=90).text
print('\n'.join([l for l in t.splitlines() if l and not l.startswith('#')][:4]))
