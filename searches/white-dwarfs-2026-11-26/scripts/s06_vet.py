"""Step 6: light-curve vetting of a periodic candidate (tic, P). Coherent refinement over all
sectors, per-transit contributions, odd/even, secondary, depth/duration, plot.
Usage: python3 s06_vet.py TIC P [label]"""
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0, '/mnt/project-files/shared-data')
import lccache as lc, wdsearch as ws, s03_search as S

def load(tic, flip=False):
    d = lc.lightcurve(tic, 'spoc2min', sectors=S.SECS[tic])
    T, Y, W, SC = [], [], [], []
    for s in d.sectors:
        m = d['sector'] == s
        r = ws.prep_sector(d['time'][m], d['pdcsap_flux'][m].astype(float), d['quality'][m], flip=flip)
        if r is None: continue
        T.append(r[0]); Y.append(np.clip(r[1], -8 * r[3], 8 * r[3])); W.append(r[2]); SC.append(np.full(len(r[0]), s))
    return d, np.concatenate(T), np.concatenate(Y), np.concatenate(W), np.concatenate(SC)

def refine(t, y, w, P, widths=(2, 4, 6, 8, 10, 13, 16, 20, 24, 30, 40)):
    T = t.max() - t.min()
    best = None
    for wd in widths:
        dP = P * P * (wd / 1440) / T / 3
        fr = 1 / np.arange(P * 0.998, P * 1.002, dP)
        o, ph = ws.bls_sector(t, y, w, fr, np.array([float(wd)]))
        i = int(np.argmax(o[:, 0]))
        if best is None or o[i, 0] > best[0]:
            best = (o[i, 0], 1 / fr[i], ph[i, 0], wd)
    dchi, Pb, phb, wd = best
    t0 = t[0] + phb * Pb
    return dict(dchi2=dchi, P=Pb, t0=t0, width_min=wd)

def per_transit(t, y, w, P, t0, wmin):
    n = np.round((t - t0) / P); dt = t - (t0 + n * P)
    inb = np.abs(dt) < wmin / 2880
    ev = {}
    for k in np.unique(n[inb]):
        mk = inb & (n == k)
        sw = w[mk].sum(); sy = (w[mk] * y[mk]).sum()
        ev[int(k)] = (-sy / sw, (-sy / sw) * np.sqrt(sw), sy * sy / sw * (1 if sy < 0 else -1))
    return ev, inb, n

def depth_at(t, y, w, P, t0, wmin, phase=0.0):
    ph = ((t - t0) / P - phase + 0.5) % 1 - 0.5
    mk = np.abs(ph * P) < wmin / 2880
    if mk.sum() == 0: return np.nan, np.nan
    sw = w[mk].sum(); return -(w[mk] * y[mk]).sum() / sw, 1 / np.sqrt(sw)

def vet(tic, P, label='', plot=True):
    d, t, y, w, sc = load(tic)
    r = refine(t, y, w, P)
    ev, inb, n = per_transit(t, y, w, r['P'], r['t0'], r['width_min'])
    contrib = np.array([v[2] for v in ev.values()])
    pos = contrib[contrib > 0]
    r['n_transits'] = int(len(ev)); r['frac_max'] = float(pos.max() / contrib.sum()) if len(pos) and contrib.sum() > 0 else np.nan
    r['depth'], r['depth_err'] = depth_at(t, y, w, r['P'], r['t0'], r['width_min'])
    odd = (n % 2 == 1)
    do, eo = depth_at(t[odd], y[odd], w[odd], r['P'], r['t0'], r['width_min']); de, ee = depth_at(t[~odd], y[~odd], w[~odd], r['P'], r['t0'], r['width_min'])
    r['odd_even_sigma'] = float(abs(do - de) / np.hypot(eo, ee))
    r['sec_depth'], r['sec_err'] = depth_at(t, y, w, r['P'], r['t0'], r['width_min'], 0.5)
    r['sec_sigma'] = float(r['sec_depth'] / r['sec_err'])
    # per sector depth S/N
    ps = {}
    for s in np.unique(sc):
        mk = sc == s; dd, ee2 = depth_at(t[mk], y[mk], w[mk], r['P'], r['t0'], r['width_min']); ps[int(s)] = round(float(dd / ee2), 2)
    r['persec_snr'] = ps
    crowd = {int(k): v.get('CROWDSAP') for k, v in d.meta['per_sector'].items()}
    r['crowdsap'] = crowd
    r['snr'] = float(r['depth'] / r['depth_err'])
    if plot:
        fig, ax = plt.subplots(2, 2, figsize=(12, 7))
        ph = ((t - r['t0']) / r['P'] + 0.5) % 1 - 0.5
        o = np.argsort(ph); nb = 200
        def binned(x, yy, edges):
            idx = np.digitize(x, edges); return np.array([yy[idx == i].mean() if (idx == i).any() else np.nan for i in range(1, len(edges))])
        e = np.linspace(-0.5, 0.5, nb + 1); ax[0, 0].plot(ph, y, ',', alpha=0.3, color='0.5'); ax[0, 0].plot(0.5 * (e[1:] + e[:-1]), binned(ph, y, e), 'k.-')
        ax[0, 0].set_title(f'TIC {tic} {label} full phase P={r["P"]:.6f} d'); ax[0, 0].set_ylim(np.percentile(y, 0.5), np.percentile(y, 99.5))
        hw = 4 * r['width_min'] / 1440 / r['P']
        e2 = np.linspace(-hw, hw, 60); mk = np.abs(ph) < hw
        ax[0, 1].plot(ph[mk] * r['P'] * 1440, y[mk], '.', ms=2, alpha=0.3, color='0.5'); ax[0, 1].plot(0.5 * (e2[1:] + e2[:-1]) * r['P'] * 1440, binned(ph, y, e2), 'ko-')
        ax[0, 1].set_xlabel('minutes from mid-transit'); ax[0, 1].set_title(f'depth {r["depth"]:.3f}±{r["depth_err"]:.3f}, width {r["width_min"]} min')
        ph2 = ((t - r['t0']) / r['P']) % 1 - 0.5; mk2 = np.abs(ph2) < hw
        ax[1, 1].plot(0.5 * (e2[1:] + e2[:-1]) * r['P'] * 1440, binned(ph2, y, e2), 'ro-'); ax[1, 1].set_title(f'phase 0.5 (secondary) {r["sec_sigma"]:.1f} sigma')
        k = sorted(ev); ax[1, 0].errorbar(k, [ev[i][0] for i in k], yerr=[ev[i][0] / ev[i][1] if ev[i][1] else 0 for i in k], fmt='.', ms=3)
        ax[1, 0].set_title(f'per-transit depth; N={len(k)}, largest share {r["frac_max"]:.2f}'); ax[1, 0].set_xlabel('epoch')
        plt.tight_layout(); plt.savefig(f'./figs/vet_{tic}_{label}.png', dpi=80); plt.close()
    return r

if __name__ == '__main__':
    import os; os.makedirs('./figs', exist_ok=True)
    r = vet(int(sys.argv[1]), float(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else '')
    print(json.dumps(r, default=float, indent=1))
