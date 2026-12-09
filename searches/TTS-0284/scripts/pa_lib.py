"""Step 4: is each pair already on a published list? Run last, after the tests.
Lists: Washington Double Star catalogue (B/wds), Tokovinin's Multiple Star Catalog (J/ApJS/235/6),
El-Badry+2021 wide binaries from Gaia (J/MNRAS/506/2269), SB9 spectroscopic orbits (B/sb9), SIMBAD.
A list that does not answer, or fails its positive control, is 'unmeasured', never 'not listed'."""
import json, sys, time, requests, csv, io
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, 'scripts')
from common import tap, f

VIZ = (('VizieR Harvard', 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'),
       ('VizieR Strasbourg', 'https://vizier.cds.unistra.fr/viz-bin/asu-tsv'))
SIM = (('SIMBAD Harvard', 'https://simbad.harvard.edu/simbad/sim-tap/sync'),
       ('SIMBAD Strasbourg', 'https://simbad.cds.unistra.fr/simbad/sim-tap/sync'))
CATS = {'WDS': 'B/wds', 'MSC': 'J/ApJS/235/6', 'ElBadry': 'J/MNRAS/506/2269', 'SB9': 'B/sb9'}
RADIUS = 15   # arcsec around the first star (WDS positions are rounded to about an arcsecond or worse)


def vizier(cat, ra, dec, rad=RADIUS):
    for name, url in VIZ:
        try:
            r = requests.get(url, params={'-source': cat, '-c': f'{ra:.6f} {dec:+.6f}', '-c.rs': str(rad), '-out.max': '20'}, timeout=60)
            if r.status_code == 200 and '#' in r.text[:50]:
                tables, n, cur = {}, 0, None
                for line in r.text.splitlines():
                    if line.startswith('#Name:'):
                        cur = line.split(':', 1)[1].strip(); tables[cur] = -3   # header, units, dashes
                    elif cur and line and not line.startswith('#'):
                        tables[cur] += 1
                return {k: max(v, 0) for k, v in tables.items() if v > 0}, name
        except Exception:      # noqa: BLE001
            pass
        time.sleep(1)
    return None, 'unmeasured'


def simbad(ra, dec, rad=RADIUS):
    q = f"SELECT main_id,otype,ra,dec FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad/3600}))"
    for name, url in SIM:
        try:
            r = requests.post(url, data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q}, timeout=60)
            if r.status_code == 200 and r.text.startswith('main_id'):
                return list(csv.DictReader(io.StringIO(r.text))), name
        except Exception:      # noqa: BLE001
            pass
    return None, 'unmeasured'


def main():
    # positive controls: a star each list must contain
    controls = {'WDS': (319.7475, 26.5521, 'WDS 21179+2630'), 'MSC': (113.6494, 31.8883, 'Castor'),
                'SB9': (113.6494, 31.8883, 'Castor'), 'ElBadry': (None, None, 'first row of the list')}
    ctrl = {}
    for k, (ra, dec, what) in controls.items():
        if ra is None:
            got, src = vizier(CATS[k], 180.0, 0.0, rad=1800)
        else:
            got, src = vizier(CATS[k], ra, dec, rad=60)
        ctrl[k] = dict(target=what, rows=got, source=src, ok=bool(got))
        print('control', k, ctrl[k])
    s, ssrc = simbad(113.6494, 31.8883, 60); ctrl['SIMBAD'] = dict(target='Castor', rows=None if s is None else len(s), source=ssrc, ok=bool(s))
    print('control SIMBAD', ctrl['SIMBAD'])
    pairs = json.load(open('data/pairs_real.json'))
    ids = sorted({p['m_id'] for p in pairs})
    pos = {}
    for i in range(0, len(ids), 200):
        rows, _ = tap(f"SELECT source_id,ra,dec FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(ids[i:i+200])})")
        pos.update({r['source_id']: (f(r['ra']), f(r['dec'])) for r in rows})

    def one(p):
        ra, dec = pos[p['m_id']]
        rec = dict(m_id=p['m_id'], t_id=p['t_id'], m_type=p['m_type'], lists={}, sources={})
        for k, cat in CATS.items():
            if not ctrl[k]['ok']:
                rec['lists'][k] = 'unmeasured'; continue
            got, src = vizier(cat, ra, dec)
            rec['lists'][k] = 'unmeasured' if got is None else ('listed' if got else 'not listed'); rec['sources'][k] = src
            if got:
                rec.setdefault('tables', {})[k] = got
        s, src = simbad(ra, dec)
        rec['sources']['SIMBAD'] = src
        rec['simbad'] = None if s is None else [dict(name=x['main_id'].strip('"'), type=x['otype'].strip('"')) for x in s]
        return rec
    with ThreadPoolExecutor(6) as ex:
        out = list(ex.map(one, pairs))
    json.dump(dict(controls=ctrl, radius_arcsec=RADIUS, pairs=out), open('data/prior_art.json', 'w'), indent=1)
    import collections
    for k in CATS:
        print(k, collections.Counter(r['lists'][k] for r in out))
    print('SIMBAD', collections.Counter('unmeasured' if r['simbad'] is None else ('object within 15 arcsec' if r['simbad'] else 'nothing') for r in out))
    print('SIMBAD types', collections.Counter(x['type'] for r in out for x in (r['simbad'] or [])).most_common(15))


if __name__ == '__main__':
    main()
