"""Which stars' prepared light curve differs between two tools/ dirs? usage: changed.py TOOLSDIR OUT.json [--real]"""
import sys, os, csv, json, hashlib
os.environ['NUMBA_NUM_THREADS']='1'
sys.path.insert(0, sys.argv[1])
from multiprocessing import Pool
import numpy as np
from transit import data, periodic
R='/home/user/transit-trial/searches/toolkit-validation-2026-11-26/data/'
tics=list(dict.fromkeys([int(r['tic']) for r in csv.DictReader(open(R+'toi_recovery.csv'))]+[int(r['tic']) for r in csv.DictReader(open(R+'null500.csv'))]))
def one(tic):
    o={}
    for inv in (True,False):
        try:
            L=data.load(tic); st=data.star(tic,gaia=False); t,f,sd,info=periodic.prep(L,invert=inv,star=st)
            o[str(inv)]=[hashlib.sha256(t.tobytes()+f.tobytes()+np.float64(sd).tobytes()).hexdigest(),info['win'],(info['rotation'] or {}).get('P')]
        except Exception as e: o[str(inv)]=['ERR '+repr(e)[:80],None,None]
    return tic,o
if __name__=='__main__':
    with Pool(4) as p: json.dump(dict(p.map(one,tics)),open(sys.argv[2],'w'))
