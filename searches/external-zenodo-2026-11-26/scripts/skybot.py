# Known asteroids within 3 arcmin of TIC 402710280 at each transit mid-time (SkyBoT cone search, observer C57 = TESS,
# VOTable output; an empty table with status OK = none; an error = unmeasured).
import requests, json, os
from astropy.io.votable import parse
import io
ev=json.load(open(os.path.expanduser('~/work/out/evfit_A_tc.json'))); out=[]
for e in ev:
    jd=e['tc_btjd']+2457000
    r=requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php',params=dict(EPOCH=jd,RA=248.5236,DEC=-63.5497,SR=0.05,LOC='C57',MIME='votable',OUTPUT='basic',FILTER=120),timeout=120)
    try:
        v=parse(io.BytesIO(r.content)); tabs=list(v.iter_tables()); n=len(tabs[0].array) if tabs else 0; st='ok'
    except Exception as ex:
        txt=r.text[:200]; n=None; st='no-table: '+txt.replace('\n',' ')
        if 'No solar system object' in r.text or 'no Solar system' in r.text.lower(): n=0; st='ok (none)'
    out.append(dict(sector=e['sector'],tc=e['tc_btjd'],http=r.status_code,n_asteroids=n,status=st)); print(out[-1])
json.dump(out,open(os.path.expanduser('~/work/out/skybot_A.json'),'w'),indent=1)
