"""TIC 244352837: SIMBAD calls it SB* from Gaia DR3 non-single-star paper (2023A&A...674A..34G). Read the Gaia DR3
non-single-star orbit tables (VizieR I/357) at the star, and run positive controls (30-arcmin cones) for every catalogue
that came back empty in s01, so a silent zero-row answer is not read as 'not listed'."""
import json, subprocess, datetime
RA, DEC = 300.91411, 25.43666
HOSTS = ['https://vizier.cfa.harvard.edu', 'https://vizier.cds.unistra.fr']
def q(cat, rad, extra=''):
    for h in HOSTS:
        url = f"{h}/viz-bin/asu-tsv?-source={cat}&-c={RA}%20{DEC}&-c.rs={rad}&-out.all&-out.add=_r&-sort=_r&-out.max=50{extra}"
        r = subprocess.run(['curl', '-sS', '-m', '60', '-w', '\n%{http_code}', url], capture_output=True, text=True)
        body, _, code = r.stdout.rpartition('\n')
        if code == '200':
            tables, cur = [], None
            for l in body.splitlines():
                if l.startswith('#RESOURCE') or l.startswith('#Table'): pass
                if l.startswith('#Name:'): cur = dict(table=l.split(':',1)[1].strip(), rows=[]); tables.append(cur); hdr=None
                elif cur is not None and l and not l.startswith('#'):
                    if hdr is None: hdr = l.split('\t')
                    elif not l.startswith('-') and set(l.strip()) - set('-') and not l.startswith('arcsec') and not l.startswith('\t'.join(['arcsec'])): cur['rows'].append(dict(zip(hdr, [x.strip() for x in l.split('\t')])))
            return dict(copy=h, tables=[t for t in tables])
    return dict(copy=None, status='UNMEASURED')
out = {}
out['nss_at_star'] = q('I/357', 5)
for t in out['nss_at_star'].get('tables', []):
    print('NSS', t['table'], len(t['rows']))
    for r in t['rows'][:3]: print('   ', {k: v for k, v in r.items() if v}.__repr__()[:900])
out['controls_30arcmin'] = {}
for cat in ['B/vsx/vsx', 'I/358/veb', 'I/358/vclassre', 'II/366', 'J/ApJS/249/18', 'J/ApJS/258/16', 'J/MNRAS/503/200', 'I/357']:
    r = q(cat, 1800, '&-out=_r')
    n = sum(len(t['rows']) for t in r.get('tables', []))
    out['controls_30arcmin'][cat] = dict(copy=r.get('copy'), rows_within_30arcmin=n, nearest_arcsec=min([float(x['_r']) for t in r.get('tables', []) for x in t['rows'] if x.get('_r','').replace('.','',1).isdigit()] or [None]) if n else None)
    print('control', cat, out['controls_30arcmin'][cat])
out['checked_utc'] = datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%MZ')
json.dump(out, open('data/nss_and_controls.json', 'w'), indent=1)
