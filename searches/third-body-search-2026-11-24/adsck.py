import os,requests,sys,json
H={'Authorization':'Bearer '+os.environ['ADS_API_TOKEN']}
C=json.load(open(sys.argv[1]))
for tic,names in C.items():
    print(f'=== TIC {tic}')
    seen=set()
    for n in [f'TIC {tic}',f'TIC{tic}',f'TIC-{tic}']+names:
        for fld in ('full','abs','title'):
            q=f'{fld}:"{n}"'
            r=requests.get('https://api.adsabs.harvard.edu/v1/search/query',params={'q':q,'fl':'bibcode,title','rows':50},headers=H).json()
            for d in r.get('response',{}).get('docs',[]):
                if d['bibcode'] in seen: continue
                seen.add(d['bibcode']); print(f'  [{n}] {d["bibcode"]} | {d["title"][0][:110]}')
