"""Match BANYAN Sigma bona fide members (Gagne+2018, J/ApJ/856/23/members) to TIC v8.2 by 2MASS id
(10" cone on the Harvard VizieR mirror); fall back to nearest within 3" when the member has no 2MASS id."""
import io, sys, time, pandas as pd, requests
from concurrent.futures import ThreadPoolExecutor
NEAR = ['ABDMG','BPMG','THA','TWA','THOR','EPSC','COL','ETAC','IC2391','CRA','XFOR','OCT','PL8','118TAU','IC2602','UCRA','CAR']
d = pd.read_csv('members.csv', dtype=str)
groups = sys.argv[1].split(',') if len(sys.argv) > 1 else NEAR
d = d[d.Assoc.isin(groups)].reset_index(drop=True)
U = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
def one(i):
    r = d.loc[i]
    for k in range(3):
        try:
            t = requests.get(U, params={'-source': 'IV/39/tic82', '-c': f"{r._RAJ2000} {r._DEJ2000}", '-c.rs': 10,
                             '-out': 'TIC,2MASS,Tmag,Teff,Rad,_r,GAIA,Dist,Disp', '-sort': '_r'}, timeout=60).text
            L = [l for l in t.splitlines() if l and not l.startswith('#')]
            if len(L) < 3: return dict(i=i, tic=None, how='none')
            m = pd.read_csv(io.StringIO('\n'.join([L[0]] + L[3:])), sep='\t', dtype=str).apply(lambda c: c.str.strip())
            m = m[~m.Disp.fillna('').isin(['DUPLICATE', 'SPLIT', 'ARTIFACT'])]
            tm = str(r['2MASS'] or '').lstrip('J')
            hit = m[m['2MASS'] == tm] if tm and tm != 'nan' else m.iloc[0:0]
            if len(hit): return dict(i=i, how='2mass', **hit.iloc[0].to_dict())
            m = m[m._r.astype(float) < 3]
            if len(m): return dict(i=i, how='nearest3', **m.iloc[0].to_dict())
            return dict(i=i, tic=None, how='none')
        except Exception as e:
            err = repr(e); time.sleep(3)
    return dict(i=i, tic=None, how='error', err=err)
with ThreadPoolExecutor(6) as ex: res = list(ex.map(one, range(len(d))))
R = pd.DataFrame(res).set_index('i')
out = d.join(R.drop(columns=['tic'], errors='ignore'), rsuffix='_tic')
out.to_csv('matched.csv', index=False); print(out.how.value_counts())
