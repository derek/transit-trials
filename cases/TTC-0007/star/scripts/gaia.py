import requests, io, json, datetime
from astropy.io.votable import parse_single_table
U='https://gaia.ari.uni-heidelberg.de/tap/sync'
def q(adql):
    r=requests.post(U,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='votable',QUERY=adql),timeout=600)
    r.raise_for_status(); return parse_single_table(io.BytesIO(r.content)).to_table()
sid=4676612253064169344
out={'fetched_utc':datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),'service':U}
ap=q(f"SELECT * FROM gaiadr3.astrophysical_parameters WHERE source_id={sid}")
print('AP rows',len(ap))
if len(ap):
    row=ap[0]; keep={c:str(row[c]) for c in ap.colnames if str(row[c]) not in ('--','nan','')}
    print(keep); out['astrophysical_parameters']=keep
# neighbours within 10 arcmin: all; and common-motion search within 1 deg
nb=q(f"""SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe,
 DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',66.18978863,-62.00845505))*3600 AS sep
 FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',66.18978863,-62.00845505,0.0167))
 ORDER BY sep""")
print('within 60 arcsec:',len(nb))
for r in nb: print(int(r['source_id']),round(float(r['sep']),1),round(float(r['phot_g_mean_mag']),2),r['parallax'],r['pmra'],r['pmdec'],r['bp_rp'],r['ruwe'])
out['within_60arcsec']=[{c:str(r[c]) for c in nb.colnames} for r in nb]
cp=q(f"""SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe,
 DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',66.18978863,-62.00845505))*3600 AS sep
 FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',66.18978863,-62.00845505,2.0))
 AND parallax BETWEEN 12 AND 24""")
print('within 2 deg with parallax 12-24 mas:',len(cp))
for r in cp: print(int(r['source_id']),round(float(r['sep'])/60,1),'arcmin G',round(float(r['phot_g_mean_mag']),2),'plx',round(float(r['parallax']),2),'+-',round(float(r['parallax_error']),2),'pm',round(float(r['pmra']),1) if r['pmra'] else None,round(float(r['pmdec']),1) if r['pmdec'] else None)
out['plx12_24_within_2deg']=[{c:str(r[c]) for c in cp.colnames} for r in cp]
json.dump(out,open('gaia_neighbours.json','w'),indent=1)
