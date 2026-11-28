"""Full-text ADS literature search for the two surviving eclipsing binaries.
Reads the token from the ADS_API_TOKEN environment variable (never stored in files)."""
import os, requests, json
tok=os.environ.get('ADS_API_TOKEN')
if not tok: raise SystemExit('ADS_API_TOKEN not set')
H={'Authorization':f'Bearer {tok}'}
U='https://api.adsabs.harvard.edu/v1/search/query'
stars={
 'TIC 53820968':['"TIC 53820968"','"TIC53820968"','"53820968"','"5608963852462065664"','"TYC 6534-2034-1"','"6534-2034-1"','"J06544271-2856542"','"065442.71-285654.2"'],
 'TIC 64143368':['"TIC 64143368"','"TIC64143368"','"64143368"','"5610556224480072448"','"J07054206-2717087"','"070542.06-271708.7"','"64143376"','"TYC 6531-97-1"'],
}
for s,terms in stars.items():
    print('==',s)
    for t in terms:
        for field in ('full','abs','title'):
            r=requests.get(U,headers=H,params={'q':f'{field}:{t}','fl':'bibcode,title','rows':50},timeout=60).json()
            docs=r.get('response',{}).get('docs',[])
            if docs: print(f'  {field}:{t} -> {len(docs)}'); [print('     ',d['bibcode'],(d.get('title') or [''])[0][:100]) for d in docs]
    # object/position search (SIMBAD-resolved)
    for q in ([f'object:"{s}"']):
        r=requests.get(U,headers=H,params={'q':q,'fl':'bibcode,title','rows':50},timeout=60).json()
        print('  ',q,'->',[d['bibcode'] for d in r.get('response',{}).get('docs',[])])
