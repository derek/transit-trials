"""TTS-0287 step 1 (Q-0130 pilot): co-moving neighbours of Gaia DR4 orbit stars closer than 40 pc (parallax > 25 mas, error < 1 mas).
(The first plan, a G < 9.5 cut and a sky-wide join, timed out at the archive's 60 s limit; the cut is now distance, which the orbit tables carry.)
Orbit stars: sources in gaiadr4.nss_two_body_orbit or nss_multiple_orbits. Neighbour: ANY Gaia DR4 source within 150 arcsec with G < 13, parallax within 15% of
the orbit star's and a sideways speed difference below min(5, max(1, 3 x escape speed of 3 Msun at the projected separation)) km/s (the TTS-0254 rule).
Neighbours need no orbit solution. Control: the same pairing with the cone centred on the orbit star's position shifted by (dra, ddec) degrees; real and control run the same code.
Usage: s01_neighbours.py SHIFT_INDEX_LIST  (0 = real sky)"""
import sys, json, math, time
sys.path.insert(0, 'searches/TTS-0287/scripts')
from common import tap, f, sep_arcsec, KMS, PLX_FRAC
from concurrent.futures import ThreadPoolExecutor
SHIFTS = [(0.0, 0.0), (0.5, 0.0), (-0.5, 0.0), (0.0, 0.5), (0.0, -0.5), (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)]
RAD = 150.0 / 3600
def orbit_stars():
    d = {}
    for tt in ('nss_multiple_orbits', 'nss_two_body_orbit'):
        for r in tap(f"SELECT source_id,ra,dec,parallax,pmra,pmdec FROM gaiadr4.{tt} WHERE parallax>25 AND parallax_error<1")[0]: d[r['source_id']] = r
    return d
def cone(m, dra, ddec):
    ra, dec = f(m['ra']) + dra, f(m['dec']) + ddec
    q = f"SELECT source_id,phot_g_mean_mag,parallax,pmra,pmdec,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{RAD})) AND phot_g_mean_mag<13 AND parallax IS NOT NULL"
    last = None
    for i in range(4):
        try: return tap(q, timeout=120)[0], None
        except RuntimeError as e: last = str(e)[:150]; time.sleep(3 * (i + 1))
    return None, last
def pairs_for(m, rows, dra, ddec):
    out = []; p1 = f(m['parallax'])
    for r in rows:
        if r['source_id'] == m['source_id']: continue
        p2 = f(r['parallax'])
        if not p2 or p2 <= 0 or abs(p1 - p2) / max(p1, p2) > 0.15: continue
        sep = sep_arcsec(f(m['ra']) + dra, f(m['dec']) + ddec, f(r['ra']), f(r['dec']))
        a_au = sep * 1000 / (0.5 * (p1 + p2)); vesc = math.sqrt(2 * 4 * math.pi ** 2 * 3.0 / a_au) * KMS; lim = min(5.0, max(1.0, 3 * vesc))
        dv = KMS * math.hypot(f(m['pmra']) - f(r['pmra']), f(m['pmdec']) - f(r['pmdec'])) / (0.5 * (p1 + p2))
        if dv < lim: out.append(dict(m_id=m['source_id'], n_id=r['source_id'], n_g=f(r['phot_g_mean_mag']), sep_arcsec=round(sep, 2), proj_au=round(a_au), dv_tan_kms=round(dv, 2), dv_limit=round(lim, 2), dist_pc=round(1000 / p1, 1)))
    return out
def main():
    stars = orbit_stars(); print(len(stars), 'orbit stars', flush=True)
    for k in [int(i) for i in sys.argv[1].split(',')]:
        dra, ddec = SHIFTS[k]; allp = []; failed = []
        with ThreadPoolExecutor(10) as ex:
            res = list(ex.map(lambda m: cone(m, dra, ddec), stars.values()))
        for m, (rows, err) in zip(stars.values(), res):
            if rows is None: failed.append(m['source_id']); continue
            allp += pairs_for(m, rows, dra, ddec)
        name = 'real' if k == 0 else f'control_ra{dra:+g}_dec{ddec:+g}'
        json.dump(dict(sky=name, orbit_stars=len(stars), pairs=allp, failed=failed), open(f'searches/TTS-0287/data/neigh_{name}.json', 'w'), indent=1)
        print(name, len(allp), 'pairs;', len({p['m_id'] for p in allp}), 'orbit stars with a neighbour; failed', len(failed), flush=True)
main()
