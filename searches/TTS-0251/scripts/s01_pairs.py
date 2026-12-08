"""Step 1: pair Gaia DR4 stars that already have a solved orbit, on the real sky and on shifted skies.

Start list M = gaiadr4.nss_multiple_orbits (stars with two orbits, or an orbit plus an extra pull).
Neighbour list T = gaiadr4.nss_two_body_orbit rows with a position (astrometric solutions).
A pair = an M star with a different T star within 30 arcsec, same distance within 15%, sideways speed
difference under 5 km/s (common.comoving). The control is the identical pairing with every M position shifted;
real and control rows go through the same function.
"""
import json, sys, collections
sys.path.insert(0, 'scripts')
from common import tap, f, sep_arcsec, comoving, RADIUS_DEG

# shifts in degrees (ra, dec): 12 control skies
SHIFTS = [(0.0, 0.0)] + [(s, 0.0) for s in (0.25, -0.25, 0.5, -0.5, 1.0, -1.0, 2.0, -2.0)] + \
         [(0.0, s) for s in (0.25, -0.25, 0.5, -0.5)]
Q = """SELECT m.source_id AS m_id, m.solution_type AS m_type, m.period AS m_p, m.period2 AS m_p2,
 m.parallax AS m_plx, m.parallax_error AS m_eplx, m.pmra AS m_pmra, m.pmdec AS m_pmdec, m.ra AS m_ra, m.dec AS m_dec,
 t.source_id AS t_id, t.solution_type AS t_type, t.period AS t_p, t.parallax AS t_plx, t.parallax_error AS t_eplx,
 t.pmra AS t_pmra, t.pmdec AS t_pmdec, t.ra AS t_ra, t.dec AS t_dec, t.significance AS t_sig
 FROM gaiadr4.nss_multiple_orbits AS m JOIN gaiadr4.nss_two_body_orbit AS t
 ON 1=CONTAINS(POINT(t.ra,t.dec),CIRCLE(m.ra+({dra}),m.dec+({ddec}),{rad}))
 WHERE t.source_id<>m.source_id AND t.ra IS NOT NULL"""


def pairs_of(rows, dra, ddec):
    out = collections.OrderedDict()
    for r in rows:
        keep, dv = comoving(f(r['m_plx']), f(r['m_pmra']), f(r['m_pmdec']), f(r['t_plx']), f(r['t_pmra']), f(r['t_pmdec']))
        if not keep:
            continue
        key = (r['m_id'], r['t_id'])
        p = out.setdefault(key, dict(m_id=r['m_id'], t_id=r['t_id'], m_type=r['m_type'], m_p=f(r['m_p']), m_p2=f(r['m_p2']),
                                     dv_tan_kms=round(dv, 3), dist_pc=round(1000 / f(r['m_plx']), 1),
                                     sep_arcsec=round(sep_arcsec(f(r['m_ra']) + dra, f(r['m_dec']) + ddec, f(r['t_ra']), f(r['t_dec'])), 3),
                                     t_solutions=[]))
        p['t_solutions'].append(dict(type=r['t_type'], period=f(r['t_p']), significance=f(r['t_sig'])))
    return list(out.values())


def main():
    summary = []; sources = set()
    for dra, ddec in SHIFTS:
        rows, src = tap(Q.format(dra=dra, ddec=ddec, rad=RADIUS_DEG)); sources.add(src)
        prs = pairs_of(rows, dra, ddec)
        name = 'real' if (dra, ddec) == (0.0, 0.0) else f'control_ra{dra:+g}_dec{ddec:+g}'
        summary.append(dict(sky=name, joined_rows=len(rows), distinct_neighbour_pairs=len({(r['m_id'], r['t_id']) for r in rows}),
                            comoving_pairs=len(prs), by_type=dict(collections.Counter(p['m_type'] for p in prs))))
        print(summary[-1])
        if name == 'real':
            json.dump(prs, open('data/pairs_real.json', 'w'), indent=1)
        else:
            json.dump(prs, open(f'data/pairs_{name}.json', 'w'), indent=1)
    ctrl = [s['comoving_pairs'] for s in summary[1:]]
    json.dump(dict(summary=summary, control_mean=sum(ctrl) / len(ctrl), control_max=max(ctrl), gaia_source_used=sorted(sources)),
              open('data/pairing_summary.json', 'w'), indent=1)
    print('control mean', sum(ctrl) / len(ctrl), 'max', max(ctrl))


if __name__ == '__main__':
    main()
