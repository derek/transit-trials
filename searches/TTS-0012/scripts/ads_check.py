"""Literature check for TTV detections: ADS full-text search for each system name plus TTV words.
Token from env ADS_API_TOKEN (never printed). Usage: python3 ads_check.py "TOI-216" "TIC 55652896" ..."""
import os, sys, json, requests
TOK = os.environ['ADS_API_TOKEN']
def q(query, rows=20):
    r = requests.get('https://api.adsabs.harvard.edu/v1/search/query', headers={'Authorization': 'Bearer ' + TOK},
                     params={'q': query, 'fl': 'bibcode,title,year', 'rows': rows, 'sort': 'date desc'}, timeout=60)
    r.raise_for_status(); return r.json()['response']
def check(names):
    nm = ' OR '.join(f'full:"{n}"' for n in names)
    res = {}
    res['ttv'] = q(f'({nm}) AND (full:"transit timing variation" OR full:"TTV" OR full:"TTVs" OR full:"orbital decay" OR full:"timing variations")')
    res['any'] = q(f'({nm})', rows=5)
    return res
if __name__ == '__main__':
    out = check(sys.argv[1:])
    print(json.dumps({k: dict(numFound=v['numFound'], docs=[(d['bibcode'], (d.get('title') or [''])[0][:110]) for d in v['docs']]) for k, v in out.items()}, indent=1))
