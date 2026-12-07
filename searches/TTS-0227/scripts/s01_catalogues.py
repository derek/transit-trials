"""Copied from searches/TTS-0221 (from TTS-0217/scripts/s04_catalogues.py (itself from TTS-0212). Is TIC 372850612 (C-0009) on a variable-star list?
Cone searches on VizieR (Harvard copy first, then CDS Strasbourg) plus SIMBAD (Harvard, then Strasbourg). Records which copy answered."""
import json, subprocess, datetime, io, csv
import sys
WHO = sys.argv[1] if len(sys.argv)>1 else 'target'
RA, DEC, GAIA = {'target': (98.11543, -61.96029, '5478288617784841216')}[WHO]
CATS = [('B/vsx/vsx', 'VSX', 30), ('I/358/vclassre', 'Gaia DR3 variability classes', 10), ('I/358/veb', 'Gaia DR3 eclipsing binaries', 10),
        ('I/358/vcc', 'Gaia DR3 compact companions', 10), ('I/358/vst', 'Gaia DR3 variability summary', 10),
        ('II/366', 'ASAS-SN variable stars (Jayasinghe+2019-21)', 60), ('J/ApJS/249/18', 'ZTF periodic variables (Chen+2020)', 60),
        ('J/ApJS/258/16', 'TESS eclipsing binaries (Prsa+2022)', 60), 
        ('J/AJ/156/241', 'ATLAS variable stars (Heinze+2018)', 60), ('J/MNRAS/503/200', 'ASAS-SN II variables (Jayasinghe+2021)', 60),
        ('I/355/gaiadr3', 'Gaia DR3 sources', 60)]
HOSTS = ['https://vizier.cfa.harvard.edu', 'https://vizier.cds.unistra.fr']
def get(url, t=60):
    r = subprocess.run(['curl', '-sS', '-m', str(t), '-w', '\n%{http_code}', url], capture_output=True, text=True)
    body, _, code = r.stdout.rpartition('\n'); return code, body
res = {}
for cat, name, rad in CATS:
    tried = []
    for h in HOSTS:
        url = f"{h}/viz-bin/asu-tsv?-source={cat}&-c={RA}%20{DEC}&-c.rs={rad}&-out.all&-out.add=_r&-sort=_r&-out.max=20"
        code, body = get(url); tried.append(f'{h.split("//")[1]}: HTTP {code}')
        if code == '200' and '#' in body:
            lines = [l for l in body.splitlines() if l and not l.startswith('#')]
            if len(lines) >= 3 and lines[0].startswith('_r') or (len(lines) >= 3):
                hdr = lines[0].split('\t'); rows = [dict(zip(hdr, l.split('\t'))) for l in lines[2:] if l.strip() and not l.startswith('-')]
            else: rows = []
            if 'Unknown catalogue' in body or '****' in body and not rows:
                res[cat] = dict(name=name, status='error from server', copy=h, note=body[:300]); break
            res[cat] = dict(name=name, status='measured', copy=h, radius_arcsec=rad, n=len(rows), rows=rows[:8]); break
    else:
        res[cat] = dict(name=name, status='UNMEASURED', tried=tried)
    r = res[cat]; print(cat, r['status'], r.get('copy'), r.get('n'), flush=True)
    for row in r.get('rows', [])[:4]: print('   ', {k: v for k, v in row.items() if v.strip()}.__repr__()[:400])
# SIMBAD
sim = {}
for h in ['https://simbad.cfa.harvard.edu', 'https://simbad.u-strasbg.fr', 'https://simbad.cds.unistra.fr']:
    code, body = get(f"{h}/simbad/sim-coo?Coord={RA}%20{DEC}&Radius=30&Radius.unit=arcsec&output.format=ASCII&list.idsel=on", 60)
    sim[h] = f'HTTP {code}'; 
    if code == '200' and 'Page unavailable' not in body and ('Number of objects' in body or 'Object' in body or 'No astronomical object' in body):
        sim = dict(status='measured', copy=h, text=body[:3000]); break
else:
    sim = dict(status='UNMEASURED', tried=sim)
res['SIMBAD'] = sim; print('SIMBAD', sim.get('status'), sim.get('copy'), sim.get('tried'))
if sim.get('status') == 'measured': print(sim['text'][:2000])
json.dump(dict(checked_utc=datetime.datetime.now(datetime.UTC).strftime('%Y-%m-%dT%H:%MZ'), position=[RA, DEC], gaia_dr3=GAIA, results=res),
          open(f'data/catalogues_{WHO}.json', 'w'), indent=1)
