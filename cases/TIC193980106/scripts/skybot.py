# Known-asteroid check (SkyBoT VOTable). The text output is EMPTY both for "no asteroids" and for some errors
# (e.g. "epoch not spanned by SkyBoT database" for observer C57), so only the VOTable QUERY_STATUS is trusted.
# 1) observer = TESS (MPC C57), radius 3'.  2) if C57 is not available for that epoch: geocentric (500) with
# radius 20' (covers TESS-vs-Earth parallax, <~12' for main-belt asteroids); flagged as fallback.
# Returns (status, list) with status in OK_C57 / OK_GEO_FALLBACK / UNMEASURED.
import requests,re,xml.etree.ElementTree as ET
U='https://ssp.imcce.fr/webservices/skybot/api/conesearch.php'
def _q(ra,dec,jd,rad,obs):
    p={'-ep':jd,'-ra':ra,'-dec':dec,'-rd':rad,'-mime':'votable','-output':'basic','-observer':obs,'-loc':0}
    for k in range(3):
        try:
            r=requests.get(U,params=p,timeout=90)
            if r.status_code==200 and '<vot:VOTABLE' in r.text: break
        except Exception: pass
    else: return 'NET',None,''
    root=ET.fromstring(r.text); ns={'v':'http://www.ivoa.net/xml/VOTable/v1.3'}
    st=[i for i in root.iter('{http://www.ivoa.net/xml/VOTable/v1.3}INFO') if i.get('name')=='QUERY_STATUS']
    if not st: return 'NOSTATUS',None,''
    if st[0].get('value')!='OK': return 'ERROR',None,(st[0].text or '')
    f=[x.get('name') for x in root.iter('{http://www.ivoa.net/xml/VOTable/v1.3}FIELD')]
    rows=[[td.text for td in tr] for tr in root.iter('{http://www.ivoa.net/xml/VOTable/v1.3}TR')]
    out=[]
    for r_ in rows:
        d=dict(zip(f,r_))
        try: out.append((d.get('Name'),float(d.get('Mv')),float(d.get('d'))))
        except Exception: out.append((d.get('Name'),float('nan'),float('nan')))
    return 'OK',out,''
def asteroids(ra,dec,btjd,vmax=19.0):
    jd=btjd+2457000
    s,a,msg=_q(ra,dec,jd,0.05,'C57')
    if s=='OK': return 'OK_C57',[x for x in a if not x[1]>vmax]
    s2,a2,msg2=_q(ra,dec,jd,20/60.,'500')
    if s2=='OK': return 'OK_GEO_FALLBACK',[x for x in a2 if not x[1]>vmax]
    return 'UNMEASURED',None
if __name__=='__main__':
    import sys; print(asteroids(float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3])))
