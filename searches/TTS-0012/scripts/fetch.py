"""Download (via the shared cache) SPOC 2-min and TESS-SPOC FFI light curves for every target star.
Writes data/fetch_log.csv: tic, source, n_sectors, error. Errors = outages -> unmeasured."""
import sys, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
D = '/mnt/project-files/discovery-tess-planets/ttv/data/'
tics = sorted(set(pd.read_csv(D + 'targets.csv')['TIC ID'].astype(int)))
lc.prefetch_lookups(tics)
rows = []
for src in ['spoc2min', 'tess-spoc']:
    for tic, d, err in lc.lightcurves(tics, src, workers=6):
        rows.append(dict(tic=tic, source=src, n_sectors=(len(d.sectors) if d is not None else 0), error=str(err) if err else ''))
        if len(rows) % 50 == 0: print(len(rows), flush=True)
    pd.DataFrame(rows).to_csv(D + 'fetch_log.csv', index=False)
lc.flush_index()
print('done')
