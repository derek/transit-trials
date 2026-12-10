"""Literature substitute for Q-0122: ADS (api.adsabs.harvard.edu) is unreachable from this container (connection refused by the
proxy, 10 Dec 2026), so tools/literature.py gives 'unavailable'. SIMBAD (Harvard copy) answered: object type and every paper
SIMBAD links to the star, by TIC id. This is NOT a full-text ADS search: 'nothing found' is unmeasured, never 'new'."""
import requests, pandas as pd, io, json
URL = 'https://simbad.harvard.edu/simbad/sim-tap/sync'
def q(sql):
    r = requests.post(URL, data=dict(request='doQuery', lang='adql', format='csv', query=sql), timeout=60)
    t = r.text.strip()
    assert r.status_code == 200 and not t.startswith('<'), t[:100]
    return pd.read_csv(io.StringIO(t))
d = pd.read_csv('data/vet20_step1.csv'); out = {}
for tic, toi in zip(d.tic, d.TOI):
    try:
        b = q("SELECT TOP 1 b.main_id, b.otype, b.sp_type FROM ident i JOIN basic b ON b.oid=i.oidref WHERE i.id='TIC %d'" % tic)
        refs = q("SELECT r.bibcode, r.title FROM ident i JOIN has_ref h ON h.oidref=i.oidref JOIN ref r ON r.oidbib=h.oidbibref WHERE i.id='TIC %d'" % tic).sort_values('bibcode', ascending=False)
        out[int(tic)] = dict(TOI=toi, main_id=b.main_id.iloc[0] if len(b) else None, otype=b.otype.iloc[0] if len(b) else None, n_refs=len(refs),
                             refs=refs.head(12).to_dict('records'))
        print(toi, tic, out[int(tic)]['main_id'], out[int(tic)]['otype'], len(refs), flush=True)
    except Exception as e:
        out[int(tic)] = dict(TOI=toi, error=str(e)[:100]); print(toi, tic, 'ERR', str(e)[:80], flush=True)
json.dump(out, open('data/simbad_lit.json', 'w'), indent=1, default=str)
