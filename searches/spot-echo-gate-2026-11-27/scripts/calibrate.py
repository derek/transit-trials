"""Choose G1_echo's tolerance and range on development data (frozen records of searches/toolkit-validation-2026-11-26).

For each candidate tolerance / largest multiple: how many upside-down (null) signals that failed ONLY the flatness
gate G1_oot are starspot echoes caught (the signals that would get through if G1_oot were loosened); how many
known-TOI signals that pass every quality gate would be hit; and the chance that a planet at a random period
(log-uniform 1-30 d) on each of the 500 null stars lands inside an echo window (planet loss). Writes numbers.json.
Run from the repository root:  python3 searches/spot-echo-gate-2026-11-27/scripts/calibrate.py
"""
import gzip,json,os,sys,numpy as np
OUT=[]
sys.path.insert(0,'tools'); import gates
cal5=gates.load('periodic_gates',5)
D='searches/toolkit-validation-2026-11-26/data/'
def L(f): return [r for r in (json.loads(l) for l in gzip.open(D+f,'rt') if l.strip()) if 'vet' in r]
null=L('periodic_null_triage.jsonl.gz'); toi=L('toi_triage.jsonl.gz')
def only_oot(r):
    res=gates.evaluate(r['vet'],r['star'],[],[],cal5)
    bad=[g for g,o,_,_ in res.outcomes if o!='pass' and g not in ('G0b_known','G0b_tce')]
    return bad==['G1_oot'], res.passed or bad==[]
for tol in (0.0002,0.0005,0.001,0.002):
  for nmax in (20,25,30):
    g=dict(multiples=[3,nmax],fractions=[3,4],tolerance=tol,min_power=0.05)
    def hit(V):
        P,rp,pw=V['P'],V['rotP'],V['rotPow']
        if not(rp==rp and pw==pw): return False
        return gates.echo_match(P,rp,g)[1]<tol and pw>0.05
    dang=[r for r in null if only_oot(r)[0]]
    ndang=sum(hit(r['vet']) for r in dang)
    nall=sum(hit(r['vet']) for r in null)
    tp=[r for r in toi if only_oot(r)[1] or True]
    toi_hit=[(r['tic'],round(r['vet']['P'],4)) for r in toi if hit(r['vet']) and gates.evaluate(r['vet'],r['star'],[],[],cal5).outcomes and all(o=='pass' for gg,o,_,_ in gates.evaluate(r['vet'],r['star'],[],[],cal5).outcomes if gg not in ('G0b_known','G0b_tce'))]
    # chance loss: per star (first record), log-uniform P in [1,30]
    stars={}
    for r in null: stars.setdefault(r['tic'],(r['vet']['rotP'],r['vet']['rotPow']))
    Ps=np.exp(np.random.default_rng(1).uniform(np.log(1),np.log(30),4000))
    loss=[]
    for rp,pw in stars.values():
        if not(rp==rp) or pw<=0.05: loss.append(0); continue
        loss.append(np.mean([gates.echo_match(P,rp,g)[1]<tol for P in Ps]))
    loss=np.array(loss)
    OUT.append(dict(tolerance=tol,n_max=nmax,only_oot_echoes_caught=ndang,only_oot_signals=len(dang),null_signals_caught=nall,null_signals=len(null),passing_toi_hit=toi_hit,chance_loss_all_pct=round(loss.mean()*100,3),chance_loss_spotted_pct=round(loss[loss>0].mean()*100,3),spotted_stars=int((loss>0).sum()),stars=len(loss)))
    print(f'tol {tol} n<= {nmax}: only-G1_oot null echoes caught {ndang}/{len(dang)}; all null signals caught {nall}/{len(null)}; passing TOIs hit {toi_hit}; chance planet loss all stars {loss.mean()*100:.2f}% , spotted stars ({(loss>0).sum()}) {loss[loss>0].mean()*100 if (loss>0).any() else 0:.2f}%')
json.dump(OUT,open('searches/spot-echo-gate-2026-11-27/data/calibration.json','w'),indent=1)
