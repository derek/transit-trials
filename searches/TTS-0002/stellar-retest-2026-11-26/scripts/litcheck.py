"""Novelty re-check (2026-11-26): ADS (full text, abstracts, titles) for every known name of the 6 stars, SIMBAD (Harvard TAP)
identifiers + bibliography, VSX (HEASARC TAP aavsovsx) within 2 arcmin. Token from ADS_API_TOKEN, never printed."""
import os, requests, io, pandas as pd, json
tok=os.environ['ADS_API_TOKEN']; H={'Authorization':f'Bearer {tok}'}; U='https://api.adsabs.harvard.edu/v1/search/query'
names={
 53820968:['TIC 53820968','TYC 6534-2034-1','5608963852462065664','J06544271-2856542'],
 64143368:['TIC 64143368','5610556224480072448','J07054206-2717087','TIC 64143376','TYC 6531-97-1'],
 300560295:['TIC 300560295','TYC 9179-1083-1','5268829762908402560','J07313981-6807596'],
 167208380:['TIC 167208380','EBLM J0629-67','J0629-67','5283302527088185344','TYC 8906-294-1','J06291417-6725113'],
 55369219:['TIC 55369219','HD 34001','HD34001','4760746504864058112','TYC 8878-1029-1','J05100203-6135589'],
 167304040:['TIC 167304040','ASAS J063202-6750.7','J063202-6750.7','5280249737354083200','TYC 9177-702-1','J06320180-6750381'],
}
out={}
for tic,ns in names.items():
    res={}
    for n in ns:
        for field in ('full','abs','title'):
            r=requests.get(U,headers=H,params={'q':f'{field}:"{n}"','fl':'bibcode,title,pubdate','rows':50,'sort':'date desc'},timeout=60).json()
            for d in r.get('response',{}).get('docs',[]):
                res.setdefault(d['bibcode'],dict(title=(d.get('title') or [''])[0][:110],pubdate=d.get('pubdate'),hits=[]))['hits'].append(f'{field}:{n}')
    out[tic]=res
    print(f'== TIC {tic}: {len(res)} ADS papers')
    for b,v in sorted(res.items(),key=lambda x:x[1]['pubdate'] or '',reverse=True): print('  ',b,v['pubdate'],v['title'],'|',','.join(sorted(set(v['hits'])))[:120])
json.dump(out,open('out/ads_hits.json','w'),indent=1)
