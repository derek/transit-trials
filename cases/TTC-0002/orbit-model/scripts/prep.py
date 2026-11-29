"""Cut every eclipse window of Metronome (TIC 55369219) out of the 2-minute light curve, divide by a local
polynomial fitted outside eclipse, bin to 6 minutes. Output: $T3_WORK/windows[_<tag>].npz
Usage: prep.py [order] [prewhiten]   order = baseline polynomial order (default 2);
       prewhiten = also subtract the star's coherent out-of-eclipse signals (pulsation.py) first.
Eclipse centres are predicted from the 26 Nov re-timing (searches/TTS-0002/stellar-retest-2026-11-26)."""
import os, sys, json; WORK = os.environ.get('T3_WORK', 'work')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(HERE, '..', '..', '..', '..')
order = int(sys.argv[1]) if len(sys.argv) > 1 else 2
prew = len(sys.argv) > 2 and sys.argv[2] == 'prewhiten'
z = np.load(WORK+'/lc2min.npz'); t, f, e, s = z['t'], z['f'].copy(), z['e'], z['s']
if prew:
    pw = json.load(open(os.path.join(HERE, '..', 'data', 'pulsation.json')))
    for S, sines in pw['per_sector_sines'].items():
        w = s == int(S)
        for fr, a, b in sines: f[w] -= a*np.cos(2*np.pi*fr*t[w])+b*np.sin(2*np.pi*fr*t[w])
D = os.path.join(REPO, 'searches/TTS-0002/stellar-retest-2026-11-26/data/')
ev = {ty: pd.read_csv(D+f'eclipse_times_TIC55369219_{nm}.csv') for ty, nm in ((0, 'pri'), (1, 'sec'))}
ev = {ty: d[d.good] for ty, d in ev.items()}
c = np.polyfit(ev[0].k, ev[0]['T'], 1); P = c[0]
oc = {ty: (d['T']-np.polyval(c, d.k+0.5*ty)).values for ty, d in ev.items()}
ks = np.arange(np.floor((t.min()-c[1])/P)-1, np.ceil((t.max()-c[1])/P)+1)
HW = 0.30; IN = 0.105; NB = 3      # window half-width, in-eclipse half-width (eclipse half-duration ~0.085 d), 2-min points per bin
T, F, E, W = [], [], [], []; cen = []; typ = []; kk = []; secs = []
for ty, off in ((0, 0.0), (1, 0.5)):
    for k in ks:
        tl = c[1]+(k+off)*P; tc = tl+np.interp(tl, ev[ty]['T'].values, oc[ty])
        w = np.abs(t-tc) < HW
        if w.sum() < 0.75*2*HW*720: continue
        tt, ff = t[w], f[w]; inn = np.abs(tt-tc) < IN
        if inn.sum() < 0.9*2*IN*720: continue
        o = ~inn
        if (tt[o] < tc).sum() < 60 or (tt[o] > tc).sum() < 60: continue
        p = np.polyfit(tt[o]-tc, ff[o], order); fn = ff/np.polyval(p, tt-tc)
        n = (len(tt)//NB)*NB
        tb = tt[:n].reshape(-1, NB); fb = fn[:n].reshape(-1, NB)
        good = (tb[:, -1]-tb[:, 0]) < (NB*2.2/1440)
        tb = tb.mean(1)[good]; fb = fb.mean(1)[good]
        ob = np.abs(tb-tc) >= IN; sig = np.std(fb[ob]); ib = ~ob
        j = len(cen); cen.append(tc); typ.append(ty); kk.append(int(k)); secs.append(int(np.median(s[w])))
        T.append(tb[ib]); F.append(fb[ib]); E.append(np.full(ib.sum(), sig)); W.append(np.full(ib.sum(), j))
T, F, E, W = map(np.concatenate, (T, F, E, W)); cen = np.array(cen); typ = np.array(typ); kk = np.array(kk); secs = np.array(secs)
o = np.argsort(cen); inv = np.empty_like(o); inv[o] = np.arange(len(o))
tag = '' if (order == 2 and not prew) else f'_o{order}' + ('_pw' if prew else '')
np.savez(WORK+f'/windows{tag}.npz', t=T, f=F, e=E, w=inv[W], cen=cen[o], typ=typ[o], k=kk[o], sec=secs[o], P=P, T0=c[1])
print(f'windows{tag}:', len(T), 'points', len(cen), 'windows', (typ == 0).sum(), 'pri', (typ == 1).sum(), 'sec; median err ppt', np.median(E)*1e3)
