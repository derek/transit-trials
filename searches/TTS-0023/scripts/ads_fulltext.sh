#!/bin/bash
# ADS full-text search for each star's names. Needs ADS_API_TOKEN in the environment (never commit it).
for q in 'full:"TIC 300560295"' 'full:"TIC 53820968"' 'full:"TIC 64143368"' 'full:"TIC 402710280"' 'full:"TIC 193980106"' 'full:"TIC 38699429"' 'full:"TIC 235057120" OR full:"TOI-7552"' 'full:"TIC 384482338" OR full:"TOI-7766"' 'full:"TYC 9179-1083-1"' 'full:"TYC 6534-2034-1"' 'full:"TYC 9041-3677-1"'; do
  echo "## $q"
  curl -s -m 40 -H "Authorization: Bearer $ADS_API_TOKEN" -G "https://api.adsabs.harvard.edu/v1/search/query" --data-urlencode "q=$q" --data-urlencode "fl=bibcode,title" --data-urlencode "rows=8" | python3 -c "
import sys,json
d=json.load(sys.stdin)['response']; print(' numFound',d['numFound'])
for x in d['docs']: print('  ',x['bibcode'],(x.get('title') or [''])[0][:110])"
done
