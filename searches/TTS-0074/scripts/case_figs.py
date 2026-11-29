"""Timing figures for the three TTS-0074 case pages (TTC-0032 to TTC-0034), from the final fits.
Top: how early or late each eclipse came (minutes; deeper and shallower eclipses, sector averages as
large dots) with the fitted third-star orbit; bottom: what is left after the orbit.
For NLTT 51361 a third panel: the third star's speeds from Irwin et al. 2018 against the orbit.
Usage: python3 case_figs.py  (needs /root/work3/etv/<tic>.npz from the sweep; see ../README.md)"""
import json, os, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import fit_ltte as f
HERE = __file__.rsplit('/scripts/', 1)[0]; REPO = HERE.rsplit('/searches/', 1)[0]
F = json.load(open(f'{HERE}/data/final_fit.json'))
CASES = {470124714: 'TTC-0032', 418292424: 'TTC-0033', 427240420: 'TTC-0034'}
NAMES = {470124714: 'TIC 470124714', 418292424: 'HD 22220 (CU Cam)', 427240420: 'NLTT 51361 (LP 107-25)'}
BT0 = 2457000.0
def yr(t): return 2014.0 + (t + BT0 - 2456658.5) / 365.25     # BTJD -> decimal year (approx.)
for tic, case in CASES.items():
    p = F[str(tic)]; T, y, e, fl = f.series_raw(tic); T0 = T.mean()
    # refit the linear terms and secondary offset at the final orbit
    import scipy.optimize as so
    m = lambda q: q[0] + q[1] * (T - T0) + q[2] * (fl == 1) + f.ltte(T, p['P2'], p['tp'], p['A_min'], p['e'], p['w'])
    q = so.least_squares(lambda q: (y - m(q)) / e, [0, 0, 0]).x
    lin = q[0] + q[1] * (T - T0) + q[2] * (fl == 1); yy = y - lin
    tt = np.linspace(T.min() - 200, T.max() + 200, 2000)
    curve = f.ltte(tt, p['P2'], p['tp'], p['A_min'], p['e'], p['w'])
    rv = tic == 427240420
    fig, ax = plt.subplots(3 if rv else 2, 1, figsize=(8, 7.5 if rv else 5.6), gridspec_kw=dict(height_ratios=[3, 1.2] + ([2.4] if rv else [])))
    for i, lab, c in ((0, 'deeper eclipses', '#2b6cb0'), (1, 'shallower eclipses', '#dd6b20')):
        g = fl == i
        ax[0].errorbar(yr(T[g]), yy[g], e[g], fmt='.', ms=3, alpha=0.35, color=c, label=lab)
        ax[1].plot(yr(T[g]), yy[g] - f.ltte(T[g], p['P2'], p['tp'], p['A_min'], p['e'], p['w']), '.', ms=3, alpha=0.5, color=c)
    ax[0].plot(yr(tt), curve, 'k-', lw=1.4, label=f"third-star orbit: {p['P2']:.0f} days")
    lo, hi = np.percentile(yy, [2, 98]); pad = 0.35 * (hi - lo); ax[0].set_ylim(lo - pad, hi + pad)
    ax[0].set_ylabel('eclipse early (−) / late (+), minutes'); ax[0].legend(fontsize=8, loc='upper left')
    ax[0].set_title(f'{NAMES[tic]}: eclipse timing, TESS 2019–2024', fontsize=11)
    ax[1].axhline(0, color='k', lw=0.8); ax[1].set_ylabel('left over, min')
    r = ax[1].get_ylim(); ax[1].set_ylim(max(r[0], lo - pad), min(r[1], hi + pad))
    for a in ax[:2]: a.set_xlim(yr(tt[0]), yr(tt[-1]))
    if rv:
        R = json.load(open(f'{HERE}/data/rv_check.json'))
        Tr = np.array(R['bjd']) - BT0; ts = np.linspace(Tr.min() - 150, Tr.max() + 150, 3000)
        from rv_check import v12
        ax[2].plot(yr(ts), R['gamma_kms'] - R['k'] * v12(ts, p['P2'], p['tp'], p['A_min'], p['e'], p['w']), 'k-', lw=1.2,
                   label='predicted from the TESS timing orbit (only the scale and zero point fitted)')
        ax[2].errorbar(yr(Tr), R['v3_obs'], 1.6, fmt='o', color='#2f855a', label='third star, measured (Irwin et al. 2018)')
        ax[2].set_ylabel('third star speed, km/s'); ax[2].set_xlabel('year'); ax[2].legend(fontsize=8)
    else:
        ax[1].set_xlabel('year')
    fig.tight_layout(); os.makedirs(f'{REPO}/cases/{case}/figures', exist_ok=True)
    fig.savefig(f'{REPO}/cases/{case}/figures/timing_{tic}.png', dpi=110); plt.close(fig)
    print(case, 'ok')
