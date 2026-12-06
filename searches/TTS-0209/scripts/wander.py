"""Measure how restless each eligible star's light is (rule: prereg/PREREGISTRATION.md, "Restless"; the same code as set A, TTS-0195).

    python3 -I wander.py stars.csv out.csv        # stars.csv has a `tic` column

wander_ppm = the slow scatter of the star's TESS-SPOC full-frame light: per sector, divide by the sector median,
average into 6-hour bins, take the robust spread (1.4826 x median absolute deviation) of the bin means, and remove
the part that white noise alone would give (the point-to-point scatter / sqrt(points per bin)), in quadrature.
Median over sectors, in parts per million. The labels (planet / false positive) are never read here.
A star with no usable light curve gets NaN: it is not measured, and is never counted as quiet.
"""
import csv, sys
import numpy as np
from multiprocessing import Pool

sys.path.insert(0, '/mnt/project-files/shared-data')
BIN_H = 6.0


def wander_ppm(t, f):
    t, f = np.asarray(t, float), np.asarray(f, float)
    ok = np.isfinite(t) & np.isfinite(f)
    t, f = t[ok], f[ok] / np.nanmedian(f[ok])
    if len(t) < 500:
        return float('nan')
    # split into sectors at gaps over 5 days
    cuts = np.where(np.diff(t) > 5)[0] + 1
    vals = []
    for tt, ff in zip(np.split(t, cuts), np.split(f, cuts)):
        if len(tt) < 300:
            continue
        ff = ff / np.median(ff)
        pt = 1.4826 * np.median(np.abs(np.diff(ff) - np.median(np.diff(ff)))) / np.sqrt(2)
        b = np.floor((tt - tt[0]) * 24 / BIN_H).astype(int)
        n = np.bincount(b)
        s = np.bincount(b, weights=ff)
        keep = n >= 10
        if keep.sum() < 8:
            continue
        m = s[keep] / n[keep]
        sd = 1.4826 * np.median(np.abs(m - np.median(m)))
        white = pt / np.sqrt(np.median(n[keep]))
        vals.append(np.sqrt(max(sd ** 2 - white ** 2, 0.0)))
    return float(np.median(vals) * 1e6) if vals else float('nan')


def one(tic):
    try:
        from transit import data
        L = data.load(int(tic))
        g = data.good(L)
        return int(tic), wander_ppm(L['t'][g], L['f'][g]), ''
    except Exception as e:   # any failure is "not measured", never "quiet"
        return int(tic), float('nan'), f'{type(e).__name__}: {str(e)[:80]}'


if __name__ == '__main__':
    tics = [int(r['tic']) for r in csv.DictReader(open(sys.argv[1]))]
    with Pool(6) as p:
        res = p.map(one, tics, chunksize=2)
    with open(sys.argv[2], 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['tic', 'wander_ppm', 'note'])
        w.writerows(res)
    print('measured', sum(1 for r in res if r[1] == r[1]), 'of', len(res))
