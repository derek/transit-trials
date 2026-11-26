"""Literature/catalogue look-ups for a TIC: SIMBAD (Harvard mirror) cone 10", VSX cone 60", TOI/CTOI, ADS by name.
Failures are reported as 'unmeasured'."""
import sys, io, os, requests, pandas as pd
sys.path.insert(0, '/mnt/project-files/shared-data'); import lccache as lc
def simbad(ra, dec, r=10):
    q = f"SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec), POINT('ICRS',{ra},{dec}))*3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',{ra},{dec},{r/3600}))=1"
    try:
        t = requests.get('https://simbad.harvard.edu/simbad/sim-tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=60)
        t.raise_for_status(); return pd.read_csv(io.StringIO(t.text))
    except Exception as e: return 'unmeasured: ' + repr(e)[:100]
def ids(main_id):
    q = f"SELECT id2.id FROM ident AS id1 JOIN ident AS id2 USING(oidref) WHERE id1.id = '{main_id}'"
    try:
        t = requests.get('https://simbad.harvard.edu/simbad/sim-tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=60)
        return list(pd.read_csv(io.StringIO(t.text)).id)
    except Exception as e: return 'unmeasured'
def refs(main_id):
    q = f"SELECT bibcode FROM ref JOIN has_ref ON oidbibref=oidbib JOIN ident USING(oidref) WHERE ident.id='{main_id}'"
    try:
        t = requests.get('https://simbad.harvard.edu/simbad/sim-tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q), timeout=60)
        return list(pd.read_csv(io.StringIO(t.text)).bibcode)
    except Exception as e: return 'unmeasured'
def ads(q, rows=20):
    H = {'Authorization': 'Bearer ' + os.environ['ADS_API_TOKEN']}
    try:
        r = requests.get('https://api.adsabs.harvard.edu/v1/search/query', params=dict(q=q, rows=rows, fl='bibcode,title'), headers=H, timeout=60).json()
        return [(d['bibcode'], d['title'][0][:90]) for d in r['response']['docs']]
    except Exception as e: return 'unmeasured'
if __name__ == '__main__':
    m = pd.read_csv('./wd_sample.csv').set_index('tic')
    for tic in map(int, sys.argv[1:]):
        r = m.loc[tic]; print('=====', tic, r.WDJname, 'G', r.Gmag)
        s = simbad(r.RA_ICRS, r.DE_ICRS); print(s if isinstance(s, str) else s.to_string())
        if not isinstance(s, str) and len(s):
            mid = s.sort_values('sep').main_id.iloc[0]; print('ids:', ids(mid)); rf = refs(mid); print('nrefs', len(rf) if not isinstance(rf, str) else rf, rf[:30] if not isinstance(rf, str) else '')
        try: v = lc.vsx_cone(tic, radius_arcsec=60); print('VSX:', v.to_string() if len(v) else 'none')
        except Exception as e: print('VSX unmeasured', repr(e)[:100])
        print('ADS:', ads(f'"{r.WDJname.strip()}" OR "TIC {tic}"'))
