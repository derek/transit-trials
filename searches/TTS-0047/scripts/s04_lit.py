"""Step 4a: download published lists of variable / binary hot subdwarfs (VizieR, Harvard mirror) for the
known-system cross-match. Each table is saved with VizieR-computed J2000 positions (_RAJ2000/_DEJ2000)."""
import requests, os, io, pandas as pd
TABLES = {
 'vangrootel2021_tess_planets_sdb': ['J/A+A/650/A205/appc', 'J/A+A/650/A205/appd2'],
 'barlow2022_tess_var_hsd': ['J/ApJ/928/20/table1', 'J/ApJ/928/20/table5'],
 'wang2023_ztf_periodic_sdb': ['J/MNRAS/524/3769/table1'],
 'sahoo2020_tess_var_sdb': ['J/MNRAS/499/5508/table1', 'J/MNRAS/499/5508/table2'],
 'sahoo2023_tess_ffi_sdb': ['J/MNRAS/519/2486/table1'],
 'baran2023_pulsators': ['J/A+A/669/A48/sources'],
 'schaffenroth2019_erebos': ['J/A+A/630/A80/tablea1'],
 'kupfer2015_sdb_binaries': ['J/A+A/576/A44/sample'],
 'pelisoli2020_sdb_ms_comp': ['J/A+A/642/A180/table1'],
 'geier2017_hsd_cat': [],
}
U = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
for name, tabs in TABLES.items():
    for t in tabs:
        r = requests.get(U, params={'-source': t, '-out.max': 'unlimited', '-out.all': '', '-out.add': '_RAJ,_DEJ'}, timeout=120)
        lines = [l for l in r.text.splitlines() if l and not l.startswith('#')]
        if len(lines) < 3: print(name, t, 'EMPTY', r.status_code); continue
        d = pd.read_csv(io.StringIO('\n'.join([lines[0]] + lines[3:])), sep='\t', low_memory=False)
        fn = f'dl/lit/{name}__{t.replace("/", "_")}.csv'; d.to_csv(fn, index=False)
        print(name, t, len(d), list(d.columns)[:12])
