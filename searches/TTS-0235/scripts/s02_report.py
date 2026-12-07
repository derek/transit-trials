"""Star report v0 (prototype): run detectors on one star, write report.json + report.md + report.png.

Detectors (each returns found / strength / chance level / not measured / one plain sentence):
  periodic   Lomb-Scargle peak on the TESS 2-min light curve (thinned to 10 min); chance level = 99th percentile of
             the peak height on 100 time-shuffled copies of the same curve. If found, the curve is folded at 2x the
             peak period (the half-period trap) and the fold's shape and odd/even minima are measured.
  companion  DIPLO's gaia_checks + pma (information flags: Gaia orbit / acceleration / image shape / RUWE etc).
Rules fixed BEFORE running (see README): found = peak power > chance level; eclipse-like = found AND fold skew < -1.0.
Usage (DIPLO venv): python -I s02_report.py <sample.csv> <outdir>
"""
import csv, json, os, sys, datetime
import numpy as np
from astropy.timeseries import LombScargle
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from transit import data, gaia_checks, pma

SKEW_CUT = -1.0
N_SHUF = 100
rng = np.random.default_rng(233)


def prep(L):
    L = data.subset(L, data.good(L)) if hasattr(data, 'subset') else L
    t, f = np.asarray(L['t'], float), np.asarray(L['f'], float)
    s = np.asarray(L['s'])
    out_t, out_f = [], []
    for sec in np.unique(s):
        m = (s == sec) & np.isfinite(f) & np.isfinite(t)
        if m.sum() < 500:
            continue
        out_t.append(t[m]); out_f.append(f[m] / np.nanmedian(f[m]))
    t = np.concatenate(out_t); f = np.concatenate(out_f)
    k = 5                                           # 2 min -> 10 min
    n = len(t) // k * k
    t = t[:n].reshape(-1, k).mean(1); f = f[:n].reshape(-1, k).mean(1)
    return t, f


def ls_peak(t, f, freq):
    p = LombScargle(t, f - f.mean()).power(freq, method='fast')
    i = int(np.argmax(p))
    return 1 / freq[i], float(p[i]), p


def fold(t, f, P, nb=100):
    ph = (t / P) % 1
    idx = np.minimum((ph * nb).astype(int), nb - 1)
    b = np.array([np.median(f[idx == i]) if (idx == i).any() else np.nan for i in range(nb)])
    return b


def detect_periodic(t, f):
    freq = np.linspace(1 / 15.0, 1 / 0.2, 40000)
    P1, pk, _ = ls_peak(t, f, freq)
    null = []
    for _ in range(N_SHUF):
        null.append(float(LombScargle(t, rng.permutation(f) - f.mean()).power(freq, method='fast').max()))
    chance = float(np.percentile(null, 99))
    found = pk > chance
    res = dict(name='periodic', peak_period_d=round(P1, 6), peak_power=round(pk, 5), chance_level=round(chance, 5),
               found=bool(found), not_measured=False)
    if found:
        P2 = 2 * P1
        b = fold(t, f, P2)
        ok = np.isfinite(b)
        bb = b[ok]
        mu, sd = bb.mean(), bb.std()
        skew = float(np.mean(((bb - mu) / sd) ** 3)) if sd > 0 else 0.0
        h = len(b) // 2
        a, c = b[:h], b[h:2 * h]
        both = np.isfinite(a) & np.isfinite(c)
        oe = float(abs(np.nanmin(a[both]) - np.nanmin(c[both])) / (np.nanmax(bb) - np.nanmin(bb))) if both.any() else None
        amp = float(np.nanmax(bb) - np.nanmin(bb))
        res.update(orbital_period_if_eclipsing_d=round(P2, 6), fold_skew=round(skew, 3), full_range=round(amp, 5),
                   odd_even_min_diff_over_range=None if oe is None else round(oe, 3),
                   eclipse_like=bool(skew < SKEW_CUT), folded=b.tolist())
    return res


def run_star(tic, outdir):
    d = os.path.join(outdir, f'TIC{tic}'); os.makedirs(d, exist_ok=True)
    rep = dict(format='star-report-v0-prototype', tic=tic, made=datetime.datetime.utcnow().isoformat() + 'Z', detectors=[])
    try:
        L = data.load(tic)
        t, f = prep(L)
        rep['data'] = dict(points_10min=len(t), days=round(float(t.max() - t.min()), 1), sectors=sorted(set(int(x) for x in np.unique(L['s']))))
        det = detect_periodic(t, f)
    except Exception as e:
        det = dict(name='periodic', not_measured=True, found=None, reason=f'{type(e).__name__}: {e}'[:200])
        t = f = None
    rep['detectors'].append(det)
    comp = dict(name='companion', not_measured=False, flags=[], found=False)
    try:
        st = data.star(tic)
        checks = list(gaia_checks.run(st)) + list(pma.run(st))
        for c in checks:
            fl = c.extra.get('flag')
            comp['flags'].append(dict(test=c.test, flag=fl, reason=c.reason[:140]))
        meas = [x for x in comp['flags'] if x['flag'] is not None]
        comp['found'] = any(x['flag'] for x in meas)
        comp['n_flagged'] = sum(1 for x in meas if x['flag'])
        comp['n_not_measured'] = sum(1 for x in comp['flags'] if x['flag'] is None)
    except Exception as e:
        comp.update(not_measured=True, found=None, reason=f'{type(e).__name__}: {e}'[:200])
    rep['detectors'].append(comp)
    # plain sentence
    if det.get('not_measured'):
        s = 'The light curve could not be read, so periodic behaviour is NOT MEASURED.'
    elif not det['found']:
        s = f"No repeating brightness change above chance (peak {det['peak_power']} vs chance level {det['chance_level']})."
    else:
        kind = 'eclipse-like dips' if det['eclipse_like'] else 'smooth repeating variation'
        s = (f"Repeating brightness change: {kind}; strongest peak at {det['peak_period_d']} d "
             f"(if eclipses, orbit {det['orbital_period_if_eclipsing_d']} d).")
    s += ' Companion flags: ' + ('NOT MEASURED.' if comp.get('not_measured') else
                                  f"{comp['n_flagged']} flagged, {comp['n_not_measured']} not measured.")
    rep['summary'] = s
    with open(os.path.join(d, 'report.json'), 'w') as fh:
        json.dump(rep, fh, indent=1)
    with open(os.path.join(d, 'report.md'), 'w') as fh:
        fh.write(f'# TIC {tic}\n\n{s}\n\n' + '\n'.join(f"- {x['test']}: {x['reason']}" for x in comp.get('flags', [])) + '\n')
    if t is not None and det.get('found') is not None:
        fig, ax = plt.subplots(1, 2, figsize=(7, 2.2), dpi=70)
        ax[0].plot(t, f, 'k.', ms=0.5); ax[0].set_title('TESS light curve', fontsize=8)
        if det.get('folded'):
            ax[1].plot(det['folded'], 'k.-', ms=2); ax[1].set_title(f"folded at {det['orbital_period_if_eclipsing_d']} d", fontsize=8)
        else:
            ax[1].text(0.1, 0.5, 'no repeating signal above chance', fontsize=8)
        fig.tight_layout(); fig.savefig(os.path.join(d, 'report.png')); plt.close(fig)
    return rep


if __name__ == '__main__':
    sample, outdir = sys.argv[1], sys.argv[2]
    rows = list(csv.DictReader(open(sample)))
    res = []
    for r in rows:
        rep = run_star(int(r['tic']), outdir)
        det, comp = rep['detectors']
        res.append(dict(tic=r['tic'], group=r['group'], truth_period=r['truth_period'],
                        periodic_found=det.get('found'), peak_period=det.get('peak_period_d', ''),
                        orbital_if_ecl=det.get('orbital_period_if_eclipsing_d', ''), eclipse_like=det.get('eclipse_like', ''),
                        fold_skew=det.get('fold_skew', ''), oe_diff=det.get('odd_even_min_diff_over_range', ''),
                        companion_found=comp.get('found'), n_flagged=comp.get('n_flagged', ''),
                        n_not_measured=comp.get('n_not_measured', ''), periodic_not_measured=det.get('not_measured')))
        print(r['tic'], r['group'], res[-1]['periodic_found'], res[-1]['peak_period'], res[-1]['eclipse_like'], res[-1]['companion_found'], flush=True)
    with open(os.path.join(outdir, 'summary.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(res[0])); w.writeheader(); w.writerows(res)
