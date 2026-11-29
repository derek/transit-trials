"""Where each case's star is in space, for the 3D map at the bottom of the Cases page.

    python3 site/tools/make_case_map.py            # every case; needs the shared cache or the network
    python3 site/tools/make_case_map.py TTC-0035   # only these cases (the rest are kept as they are)

Writes site/content/case-map.json: for each case folder, the Gaia DR3 source of its star (found with
lccache.gaia_for_tic, which goes through the DR2 -> DR3 neighbourhood table because the TIC lists DR2 ids),
its position (epoch 2016) and its parallax. The site build turns the parallax into a distance (1000 / parallax
in milliarcseconds = parsecs; 1 parsec = 3.2616 light-years) and places the star around the Sun. The build
needs no network: run this by hand after adding a case and commit the file. A case without a row is simply
left off the map, and the page says how many are missing.

The TIC number comes from site/content/case-images/<case>/images.json (site/tools/fetch_case_images.py), so
run that first for a new case.
"""
import datetime
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
OUT = os.path.join(HERE, 'content', 'case-map.json')


def row_for(folder):
    import lccache
    with open(os.path.join(HERE, 'content', 'case-images', folder, 'images.json')) as f:
        tic = json.load(f)['tic']
    g = lccache.gaia_for_tic(tic)
    plx, err = float(g['parallax']), float(g['parallax_error'])
    if not (math.isfinite(plx) and plx > 0):
        raise SystemExit(f'{folder}: TIC {tic} has no usable Gaia parallax ({plx}); leave it off the map')
    return {'tic': int(tic), 'gaia_dr3': str(int(g['source_id'])), 'match': g.get('_match'),
            'ra': round(float(g['ra']), 6), 'dec': round(float(g['dec']), 6),
            'parallax_mas': round(plx, 4), 'parallax_error_mas': round(err, 4),
            'ruwe': None if g.get('ruwe') is None else round(float(g['ruwe']), 2)}


def main(only):
    old = {}
    if os.path.exists(OUT):
        with open(OUT) as f:
            old = json.load(f).get('cases', {})
    folders = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, 'cases', 'TTC-*', 'case.yaml')))
    todo = [f for f in folders if not only or f in only]
    cases = {k: v for k, v in old.items() if k in folders}
    for folder in todo:
        if not os.path.exists(os.path.join(HERE, 'content', 'case-images', folder, 'images.json')):
            print(f'{folder}: no images.json yet (run site/tools/fetch_case_images.py first); skipped')
            continue
        cases[folder] = row_for(folder)
        r = cases[folder]
        print(f"{folder}: TIC {r['tic']} -> Gaia DR3 {r['gaia_dr3']} ({r['match']}), "
              f"parallax {r['parallax_mas']} +- {r['parallax_error_mas']} mas, ~{3261.6 / r['parallax_mas']:,.0f} light-years")
    out = {'made_by': 'site/tools/make_case_map.py',
           'fetched_utc': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'source': 'Gaia DR3 (gaiadr3.gaia_source) via tools/lccache.py gaia_for_tic',
           'note': 'ra/dec at epoch 2016.0 in degrees; distance = 1000 / parallax_mas parsecs',
           'cases': dict(sorted(cases.items()))}
    with open(OUT, 'w') as f:
        json.dump(out, f, indent=1)
        f.write('\n')
    print(f'wrote {os.path.relpath(OUT, ROOT)} ({len(cases)} cases)')


if __name__ == '__main__':
    main(set(sys.argv[1:]))
