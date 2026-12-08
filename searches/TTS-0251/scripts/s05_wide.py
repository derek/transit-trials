"""Step 5: widen the ring to 150 arcsec, and let the neighbour come from either orbit table (two-body OR multiple).
Known-answer: Swarm (Gaia 5448465052078103040) must come back with its group 2 star 5448465189517583360 (114 arcsec).
Speed rule scales with separation: sideways speed difference < min(5, max(1, 3 x escape speed of 3 Msun at the projected separation)).
The pairing function and the shifted-sky controls are the same for real and control skies."""
import json, math, sys, collections
sys.path.insert(0, 'scripts')
from common import tap, f, sep_arcsec, KMS, PLX_FRAC

RING = 150.0 / 3600
SHIFTS = [(0.0, 0.0)] + [(s, 0.0) for s in (0.25, -0.25, 0.5, -0.5, 1.0, -1.0, 2.0, -2.0)] + [(0.0, s) for s in (0.25, -0.25, 0.5, -0.5)]
TABLES = {'nss_two_body_orbit': 'gaiadr4.nss_two_body_orbit', 'nss_multiple_orbits': 'gaiadr4.nss_multiple_orbits'}
Q = """SELECT m.source_id AS m_id, m.solution_type AS m_type, m.period AS m_p, m.parallax AS m_plx, m.pmra AS m_pmra, m.pmdec AS m_pmdec, m.ra AS m_ra, m.dec AS m_dec,
 t.source_id AS t_id, t.solution_type AS t_type, t.period AS t_p, t.parallax AS t_plx, t.pmra AS t_pmra, t.pmdec AS t_pmdec, t.ra AS t_ra, t.dec AS t_dec
 FROM gaiadr4.nss_multiple_orbits AS m JOIN {tt} AS t
 ON 1=CONTAINS(POINT(t.ra,t.dec),CIRCLE(m.ra+({dra}),m.dec+({ddec}),{rad}))
 WHERE t.source_id<>m.source_id AND t.ra IS NOT NULL AND t.parallax IS NOT NULL AND m.parallax IS NOT NULL
 AND m.ra >= {ra0} AND m.ra < {ra1}"""


def keep(r, dra, ddec):
    p1, p2 = f(r['m_plx']), f(r['t_plx'])
    if not p1 or not p2 or p1 <= 0 or p2 <= 0 or abs(p1 - p2) / max(p1, p2) > PLX_FRAC:
        return None
    sep = sep_arcsec(f(r['m_ra']) + dra, f(r['m_dec']) + ddec, f(r['t_ra']), f(r['t_dec']))
    a_au = sep * 1000 / (0.5 * (p1 + p2))
    vesc = math.sqrt(2 * 4 * math.pi ** 2 * 3.0 / a_au) * KMS
    lim = min(5.0, max(1.0, 3 * vesc))
    dv = KMS * math.hypot(f(r['m_pmra']) - f(r['t_pmra']), f(r['m_pmdec']) - f(r['t_pmdec'])) / (0.5 * (p1 + p2))
    if dv >= lim:
        return None
    return dict(m_id=r['m_id'], t_id=r['t_id'], m_type=r['m_type'], t_type=r['t_type'], sep_arcsec=round(sep, 2), proj_au=round(a_au), dv_tan_kms=round(dv, 2), dv_limit=round(lim, 2), dist_pc=round(1000 / p1, 1))


def tap_retry(q, tries=4):
    import time
    for i in range(tries):
        try:
            return tap(q)
        except RuntimeError:
            time.sleep(5 * (i + 1))
    raise RuntimeError('slice failed after retries: unmeasured')


def run(dra, ddec):
    out = {}; src = set()
    from concurrent.futures import ThreadPoolExecutor
    jobs = [(tt, a) for tt in TABLES.values() for a in range(0, 360, 10)]     # 36 slices of first-star RA, so no query nears the archive's 60 s limit
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(lambda j: tap_retry(Q.format(tt=j[0], dra=dra, ddec=ddec, rad=RING, ra0=j[1], ra1=j[1] + 10)), jobs))
    for rows, s in res:
        src.add(s)
        for r in rows:
            k = keep(r, dra, ddec)
            if k:
                key = tuple(sorted((k['m_id'], k['t_id'])))   # a pair of two multiple-orbit stars is one pair, not two
                out.setdefault(key, k)
    return list(out.values()), src


def main():
    summ = []; srcs = set()
    shifts = SHIFTS if len(sys.argv) < 2 else [SHIFTS[int(i)] for i in sys.argv[1].split(',')]
    for dra, ddec in shifts:
        prs, s = run(dra, ddec); srcs |= s
        name = 'real' if (dra, ddec) == (0.0, 0.0) else f'control_ra{dra:+g}_dec{ddec:+g}'
        summ.append(dict(sky=name, pairs=len(prs), beyond_30_arcsec=sum(p['sep_arcsec'] > 30 for p in prs)))
        print(summ[-1])
        json.dump(prs, open(f'data/wide_{name}.json', 'w'), indent=1)
    if len(sys.argv) >= 2 and '0' not in sys.argv[1].split(','):
        return
    real = json.load(open('data/wide_real.json'))
    swarm = [p for p in real if '5448465052078103040' in (p['m_id'], p['t_id'])]
    print('swarm pairs', swarm)
    ctrl = [s['pairs'] for s in summ[1:]]
    json.dump(dict(ring_arcsec=150, summary=summ, control_mean=(sum(ctrl) / len(ctrl) if ctrl else None), control_max=(max(ctrl) if ctrl else None), swarm=swarm, gaia_source_used=sorted(srcs)),
              open('data/wide_summary.json', 'w'), indent=1)
    print('controls', ctrl)

if __name__ == '__main__':
    main()
