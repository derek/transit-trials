import json,numpy as np,sys
d=json.load(open(f'pix_{sys.argv[1]}.json')); g=d['gaia']; out=d['out']
ks=sorted(set(k for o in out for k in o if k.startswith('src')),key=lambda k:int(k[3:]))
rows=[]
for k in ks:
    v=np.array([o[k][:2] for o in out if k in o]); wv=1/v[:,1]**2; a=np.sum(v[:,0]*wv)/wv.sum(); e=1/np.sqrt(wv.sum())
    i=int(k[3:]); rows.append((a/e,g[i]['sep'],g[i]['g'],a,e))
for r in sorted(rows,reverse=True)[:5]: print('sigma %.1f sep %.1f G %.1f amp %.4f +- %.4f'%r)
