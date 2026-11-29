#!/usr/bin/env python3
"""Figures for the case page of TIC 454140642.

    python3 cases/TTC-0035/scripts/figures.py     # writes figures/lightcurve_s98.png and figures/timing.png
"""
import csv
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CASE = os.path.dirname(HERE)
BTJD = 2457000.0
CA, CB = '#1f6fd0', '#c9541a'
FIXED = {'A': (13.6239, 2458454.4688), 'B': (10.3928, 2458445.5610)}


def lightcurve():
    lcf = np.load(os.path.join(CASE, 'data', 'tess_lc.npz'))
    t, f = lcf['s98_t'], lcf['s98_f']
    ecl = json.load(open(os.path.join(CASE, 'data', 'compare.json')))['eclipses']
    fig, ax = plt.subplots(figsize=(10, 3.6), dpi=150)
    ax.plot(t, (f - 1) * 100, '.', ms=1, color='#555555')
    for e in ecl:
        if e['sector'] != 98:
            continue
        col = '#111111' if e['blended_with_other_pair'] else (CA if e['pair'] == 'A' else CB)
        near = np.abs(t - e['btjd']) < 0.2
        low = (f[near].min() - 1) * 100 if near.any() else -e['depth'] * 100
        ax.annotate('A+B' if e['blended_with_other_pair'] else e['pair'], (e['btjd'], low - 1.6), ha='center',
                    color=col, fontsize=9, fontweight='bold')
    ax.set_xlabel('Time (days, BJD - 2457000): 14 November 2025 to 5 January 2026')
    ax.set_ylabel('Brightness change (%)')
    ax.set_ylim(-16.5, 1.5)
    ax.set_title('TESS sector 98, 2-minute light curve: eclipses of pair A (blue) and pair B (orange)', fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(CASE, 'figures', 'lightcurve_s98.png'))
    plt.close(fig)


def timing():
    model = list(csv.DictReader(open(os.path.join(CASE, 'data', 'model_eclipses.csv'))))
    paper = list(csv.DictReader(open(os.path.join(CASE, 'data', 'kostov2021_eclipse_times.csv'))))
    ours = json.load(open(os.path.join(CASE, 'data', 'compare.json')))['eclipses']
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.4), dpi=150, sharex=True)
    for ax, pair, col in ((axes[0], 'A', CA), (axes[1], 'B', CB)):
        P, T0 = FIXED[pair]
        for kind, ls in (('primary', '-'), ('secondary', '--')):
            mt = np.array([float(m['bjd']) for m in model if m['pair'] == pair and m['kind'] == kind])
            ref = mt[np.argmin(abs(mt - T0))] if kind == 'primary' else mt[np.argmin(abs(mt - T0 - P / 2))]
            oc = (mt - (ref + np.round((mt - ref) / P) * P)) * 1440
            yr = 2000 + (mt - 2451544.5) / 365.25
            ax.plot(yr, oc / 60, ls, color=col, lw=1, alpha=.8,
                    label=f'published model: {"smaller" if kind == "primary" else "larger"} star in front')
            def resid(times):
                times = np.asarray(times, float)
                k = np.searchsorted(mt, times).clip(1, len(mt) - 1)
                k = np.where(abs(mt[k - 1] - times) < abs(mt[k] - times), k - 1, k)
                return (times - (ref + np.round((times - ref) / P) * P)) * 1440 / 60, 2000 + (times - 2451544.5) / 365.25
            pt = [float(r['bjd']) for r in paper if r['pair'] == pair and ((float(r['cycle']) % 1 == 0) == (kind == 'primary'))]
            y, x = resid(pt)
            ax.plot(x, y, 'o', mfc='white', mec=col, ms=5, label='eclipse times listed in the paper (2008-2021)' if kind == 'primary' else None)
            ot = [r['btjd'] + BTJD for r in ours if r['pair'] == pair and r['kind'] == kind and r['sector'] == 98
                  and not r['blended_with_other_pair'] and r['err_min'] < 3]
            if ot:
                y, x = resid(ot)
                ax.plot(x, y, 'D', color='k', ms=5, label='our TESS times, Nov-Dec 2025 (not used by the paper)' if kind == 'primary' else None)
        ax.axhline(0, color='#999', lw=.6)
        ax.set_ylabel('hours early (-) or late (+)')
        ax.set_title(f'Pair {pair} ({P:.2f} days): eclipse times against a fixed schedule', fontsize=10)
        ax.legend(fontsize=7.5, loc='lower left')
    axes[1].set_xlabel('Year')
    axes[1].set_xlim(2008.5, 2027)
    fig.tight_layout()
    fig.savefig(os.path.join(CASE, 'figures', 'timing.png'))
    plt.close(fig)


if __name__ == '__main__':
    os.makedirs(os.path.join(CASE, 'figures'), exist_ok=True)
    lightcurve()
    timing()
