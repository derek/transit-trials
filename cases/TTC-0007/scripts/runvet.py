import pandas as pd,json,sys,vet
from multiprocessing import Pool
c=pd.read_csv(sys.argv[1]); out=sys.argv[2]
def f(r):
    try: return vet.vet(int(r[0]),float(r[1]))
    except Exception as e: return dict(tic=int(r[0]),err=str(e))
with Pool(int(sys.argv[3])) as p, open(out,'w') as fo:
    for o in p.imap_unordered(f,list(zip(c.tic,c.P))): fo.write(json.dumps(o)+'\n'); fo.flush()
