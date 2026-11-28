import json, requests, io, pandas as pd
B=json.load(open('basics.json'))
for t,b in B.items():
    q=("SELECT b.main_id,b.otype,b.ra,b.dec,b.nbref,DISTANCE(POINT('ICRS',b.ra,b.dec),POINT('ICRS',%f,%f))*3600 AS sep "
       "FROM basic AS b WHERE CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',%f,%f,0.05))=1 ORDER BY sep")%(b['ra'],b['dec'],b['ra'],b['dec'])
    try:
        r=requests.post('https://simbad.harvard.edu/simbad/sim-tap/sync',data=dict(request='doQuery',lang='adql',format='csv',query=q),timeout=60)
        df=pd.read_csv(io.StringIO(r.text)); print('==',t,len(df)); print(df.head(12).to_string())
    except Exception as e: print('==',t,'ERR',repr(e)[:200])
