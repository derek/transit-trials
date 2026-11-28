"""Fetch TESScut 15x15 cutouts for the 2-min sectors of the three cases, with positions from the
Prsa+2022 table (MAST TIC look-up was failing on 28 Nov, so lccache._coords is bypassed)."""
import sys, json
sys.path.insert(0, '/home/user/transit-trials/tools')
import lccache as lc, pandas as pd
T = pd.read_csv('/home/user/transit-trials/searches/TTS-0059/data/targets.csv').drop_duplicates('TIC').set_index('TIC')
FS = json.load(open('/home/user/transit-trials/searches/TTS-0059/data/fetch_status.json'))
lc._coords = lambda tic: (float(T.loc[int(tic), 'RAJ2000']), float(T.loc[int(tic), 'DEJ2000']))
for tic in map(int, sys.argv[1:]):
    secs = FS[str(tic)]['sectors']
    out = lc.tesscut(tic, sectors=secs, size=15, workers=4)
    print(tic, len(secs), 'wanted', len(out), 'got', sorted(out), flush=True)
    g = lc.gaia_cone(ra=lc._coords(tic)[0], dec=lc._coords(tic)[1], radius_arcsec=100)
    g.assign(tic=tic).to_csv(f'/root/work2/pixel/gaia100_{tic}.csv', index=False)
print('done', flush=True)
