"""Planted planets on real fast rotators: variants of the spot handling. usage: bench.py OUT.json"""
import csv, sys, json, os
os.environ['NUMBA_NUM_THREADS']='1'
from multiprocessing import Pool
sys.path.insert(0,'.')
import numpy as np
from transit import data, periodic, inject
W='/tmp/claude-0/-home-user/741aea60-e5f0-5a4f-ba58-094cd054313e/scratchpad/w/'
VAR={'F_final':(3,0.5),'E_06':(3,0.6),'A_fix3':(1,1.0),'B_passes3':(3,1.0),'C_window':(1,0.5),'D_both':(3,0.5)}
def jobs():
    rows=json.load(open(W+'rotscan.json'))
    tois={int(r['tic']) for r in csv.DictReader(open('../searches/toolkit-validation-2026-11-26/data/toi_recovery.csv'))}
    rot=[r['tic'] for r in rows if r.get('info') and r['info'].get('chunks',0)>=0.5*r['npts']*15/1440/7 and r['tic'] not in tois]
    rng=np.random.default_rng(11); J=[]
    for tic in sorted(rot):
        P=float(np.exp(rng.uniform(np.log(1.0),np.log(30.0)))); rp=float(rng.uniform(1.5,4.0)); ph=float(rng.uniform(0,1))
        J.append((tic,P,rp,ph))
    return J
def one(a):
    tic,P,rp,ph,variants=a
    out=dict(tic=tic,P=P,rp=rp)
    try:
        L=data.load(tic); st=data.star(tic,gaia=False)
        D0=periodic.ref_duration(st); durh=D0/0.85*(P/10)**(1/3)*24
        depth=(rp*6371e3/(st['rad']*6.957e8))**2
        Li=inject.periodic(L,P,float(L['t'][0]+ph*P),durh,depth)
        out.update(depth=depth,durh=durh)
        for v in variants:
            periodic.ROT_PASSES,periodic.ROT_WIN_SCALE=VAR[v]; periodic.ROT_WIN_MIN=0.3 if v=='E_06' else 0.25
            for tag,LL,inv in (('inj',Li,False),('null',L,True)):
                pr=periodic.prep(LL,star=st,invert=inv); res=periodic.search(LL,st,prepped=pr,invert=inv)
                pk=res['peaks']
                d=dict(sd=pr[2],win=pr[3]['win'],top={m:max([p['sde'] for p in pk if p['mode']==m],default=None) for m in ('semi','coherent')})
                if tag=='inj':
                    hit=[p for p in pk if abs(p['P']/P-1)<0.003]
                    d['hit']={m:max([p['sde'] for p in hit if p['mode']==m],default=None) for m in ('semi','coherent')}
                out[v+'_'+tag]=d
    except Exception as e:
        out['error']=repr(e)[:200]
    return out
if __name__=='__main__':
    variants=sys.argv[2].split(',')
    J=[j+(variants,) for j in jobs()]
    print(len(J),'rotators',flush=True)
    with Pool(4) as p, open(sys.argv[1],'w') as fh:
        for i,r in enumerate(p.imap_unordered(one,J)):
            fh.write(json.dumps(r)+'\n'); fh.flush()
            if i%10==0: print(i,flush=True)
    print('DONE')
