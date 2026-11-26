"""SIMBAD references for the targets and their bright neighbours (Harvard mirror; the Strasbourg host returned 404 on 2026-11-26)."""
import requests, io, pandas as pd
for name in ['TYC 9179-1083-1','TYC 9041-3677-1','Gaia DR3 4676612253064169344','TYC 6531-97-1','HD  53914','TYC 6534-1796-1']:
    q='SELECT r.bibcode, r."title" FROM basic AS b JOIN has_ref AS h ON h.oidref=b.oid JOIN ref AS r ON r.oidbib=h.oidbibref WHERE b.main_id=\'%s\''%name
    r=requests.post('https://simbad.harvard.edu/simbad/sim-tap/sync',data=dict(request='doQuery',lang='adql',format='csv',query=q),timeout=60)
    if r.text.lstrip().startswith('<'): print('==',name,'UNMEASURED (error from SIMBAD)'); continue
    df=pd.read_csv(io.StringIO(r.text)); print('==',name,len(df))
    for _,x in df.sort_values(df.columns[0],ascending=False).iterrows(): print('  ',x.iloc[0],str(x.iloc[1])[:120])
