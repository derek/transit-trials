"""O-C (observed minus predicted transit time) plots for given TOIs, real planet and two of its own fakes."""
import sys, os, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ttvlib as T
RES = os.path.expanduser('~/ttv/results/'); FIG = '/mnt/project-files/discovery-tess-planets/ttv/figures/'
for toi in sys.argv[1:]:
    r = json.load(open(RES + f'{float(toi):.2f}.json'))
    fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    def draw(a, times, P, lab, col):
        d = {k: np.array(v) for k, v in times.items()}
        ok = (d['status'] == 'ok')
        n, t, e = d['epoch'][ok].astype(float), d['tc'][ok].astype(float), d['err'][ok].astype(float)
        p, _, res, _ = T.linfit(n, t, e)
        a.errorbar(t, res * 1440, e * 1440, fmt='o', ms=3, color=col, label=lab, alpha=0.8)
        return d, ok
    d, ok = draw(ax[0], r['real']['times'], r['real']['P'], f"TOI-{toi} real transits", 'k')
    ax[0].set_ylabel('O-C (min)'); ax[0].legend(fontsize=8)
    sc = ax[0].scatter
    fk = [f for f in r['fakes'] if f['set'] == 'A' and f.get('stats') and f['stats'].get('times')][:2]
    for f, c in zip(fk, ['tab:blue', 'tab:orange']):
        draw(ax[1], f['stats']['times'], r['real']['P'], f"fake at phase {f['phase']}", c)
    ax[1].set_ylabel('O-C (min)'); ax[1].set_xlabel('time (BTJD = BJD - 2457000)'); ax[1].legend(fontsize=8)
    ax[0].set_title(f"TOI-{toi} (TIC {r['tic']}), P = {r['real']['P']:.5f} d; bottom: same star, fake transits (noise baseline)", fontsize=9)
    plt.tight_layout(); plt.savefig(FIG + f'oc_TOI{toi}.png', dpi=110); plt.close()
    print('wrote', toi)
