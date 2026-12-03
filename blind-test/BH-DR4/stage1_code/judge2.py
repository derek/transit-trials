import pickle,glob,json,numpy as np
rows={r['code']:r for r in json.load(open('rows.json'))}
RB={}
for f in glob.glob('rob_*.pkl'): RB.update(pickle.load(open(f,'rb')))
R={}
for f in glob.glob('res_*.pkl'): R.update(pickle.load(open(f,'rb')))
out={}
for c in sorted(rows):
    x=rows[c]; rb=RB[c]; r=R[c]; u2=r['ufac']**2
    full=rb['full']; gbest=full[0]
    chi_pubP=r['chi_orb']
    d_pub=(chi_pubP-gbest[0])/u2      # >0: something beats the published-period orbit
    others=[f for f in full if abs(np.log(f[1]/r['P']))>0.05]
    d_alt=((others[0][0]-min(gbest[0],chi_pubP))/u2) if others else 99
    hP=[h['P'] for h in rb['halves']]; ha=[h['a0'] for h in rb['halves']]
    halves_ok=all(abs(np.log(p/r['P']))<0.05 for p in hP)
    a_ratio=[a/r['a0'] for a in ha]
    x.update(d_pub=d_pub,gbestP=gbest[1],d_alt=d_alt,altP=others[0][1] if others else None,halfP=hP,half_a0ratio=a_ratio,halves_ok=halves_ok)
    out[c]=x
    print(f"{c} P={r['P']:7.1f} glob={gbest[1]:7.1f} dpub={d_pub:7.1f} alt={x['altP'] or 0:7.1f} dalt={d_alt:6.1f} halvesP={[round(p,1) for p in hP]} a0ratio={[round(a,2) for a in a_ratio]} f={x['f'][1]:.2f} M2lo={x['M2'][0]:.2f} {'G' if x['evol'] else 'MS'} dark={x['dark']} u={r['ufac']:.1f}")
json.dump(out,open('rows2.json','w'),indent=1,default=float)
