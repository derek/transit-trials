"""Main-sequence magnitudes by mass from the Pecaut & Mamajek dwarf table, for dr4_forecast.py.
The table is not stored in the repo; download it first:
  curl -o EEM_dwarf_UBVIJHK_colors_Teff.txt https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt
and set EEM_TABLE to its path (light_check.json records the sha256 of the copy used on 29 Nov 2026)."""
import os, numpy as np, pandas as pd
EEM = os.environ.get('EEM_TABLE', '/root/work4/eem.txt')
cols, rows = None, []
for line in open(EEM, encoding='latin-1'):
    if line.startswith('#SpT'):
        if cols is None: cols = line[1:].split(); continue
        if rows: break
    if cols and line.strip() and not line.startswith('#'):
        p = line.split()
        if len(p) >= len(cols) and p[0].endswith('V'): rows.append(p[:len(cols)])
T = pd.DataFrame(rows, columns=cols)
for c in ('Msun', 'M_G', 'Bp-Rp', 'G-Rp', 'M_Ks'): T[c] = pd.to_numeric(T[c], errors='coerce')
T = T.dropna(subset=['Msun', 'M_G', 'Bp-Rp', 'G-Rp', 'M_Ks']).sort_values('Msun').drop_duplicates('Msun')
_x = np.log10(T.Msun.values)
def mags(m):
    """absolute G, BP, RP, Ks of a main-sequence star of mass m (Suns)."""
    x = np.log10(m); G = np.interp(x, _x, T.M_G.values); rp = G - np.interp(x, _x, T['G-Rp'].values)
    return np.array([G, rp + np.interp(x, _x, T['Bp-Rp'].values), rp, np.interp(x, _x, T.M_Ks.values)])
