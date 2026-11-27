import csv, sys, json, os
from multiprocessing import Pool
sys.path.insert(0,'.')
os.environ['NUMBA_NUM_THREADS']='1'
from transit import data, periodic
import numpy as np
R='../searches/toolkit-validation-2026-11-26/data/'
tics=[int(r['tic']) for r in csv.DictReader(open(R+'toi_recovery.csv'))]+[int(r['tic']) for r in csv.DictReader(open(R+'null500.csv'))]
tics=list(dict.fromkeys(tics))
def one(t):
    try:
        L=data.load(t); g=data.good(L)
        tb,fb,_=periodic.binlc(L['t'][g],L['f'][g].astype(float),15/1440.)
        f1,info=periodic.remove_rotation(tb,fb,passes=1); f3,info3=periodic.remove_rotation(tb,fb)
        n=len(np.arange(tb[0],tb[-1],7.0))
        return dict(tic=t,info=info,info3=info3,nseas=len(periodic.seasons(tb)),npts=len(tb))
    except Exception as e: return dict(tic=t,error=repr(e)[:100])
if __name__=='__main__':
    with Pool(4) as p: rows=p.map(one,tics)
    json.dump(rows,open(sys.argv[1],'w'))
    rot=[r for r in rows if r.get('info') and r['info'].get('chunks')]
    print(len(rows),'stars;',sum('error' in r for r in rows),'errors;',len(rot),'with a pattern removed')
    for r in sorted(rot,key=lambda r:-r['info']['chunks']): print(r['tic'],r['info'],'3-pass patterns',r['info3'].get('patterns'),'seasons',r['nseas'])
