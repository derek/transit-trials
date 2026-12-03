import sys, json, glob, numpy as np
sys.path.insert(0, '/home/user/transit-trials/tools')
import gates; gates.load('periodic_gates', 8)
from transit import data, periodic
tics = sorted({json.loads(l)['tic'] for f in glob.glob('v2_*.jsonl') for l in open(f)})
done = {json.loads(l)['tic'] for l in open('beta.jsonl')} if __import__('os').path.exists('beta.jsonl') else set()
out = open('beta.jsonl', 'a')
for tic in tics:
    if tic in done: continue
    try:
        L = data.load(tic); st = data.star(tic, gaia=False)
        t, f, sd, info = periodic.prep(L, star=st)
        r = {}
        for nb in (8, 16):           # 2 h and 4 h
            m = len(f) // nb * nb
            # bins of consecutive points only within contiguous data
            x = f[:m].reshape(-1, nb); tt = t[:m].reshape(-1, nb)
            ok = (tt[:, -1] - tt[:, 0]) < nb * 0.0105 * 1.5
            s = np.std(x[ok].mean(1)); s = 1.4826 * np.median(np.abs(x[ok].mean(1) - np.median(x[ok].mean(1))))
            r[f'beta_{nb}'] = float(s / (sd / np.sqrt(nb)))
        out.write(json.dumps(dict(tic=tic, sd=float(sd), Tmag=st.get('Tmag'), rad=st.get('rad'), teff=st.get('teff'), **r)) + '\n'); out.flush()
    except Exception as e:
        out.write(json.dumps(dict(tic=tic, error=str(e))) + '\n')
