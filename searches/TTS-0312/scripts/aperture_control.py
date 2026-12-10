"""TTS-0312 control: same early-vs-late comparison with the real transit removed and a constant-depth dip planted at 3 other phases (SPOC and own 3x3)."""
import sys, json
src = open('searches/TTS-0312/scripts/aperture.py').read().split('out = {}')[0]
exec(src)
out = {}
for tic, (early, late) in PLAN.items():
    r = smp.loc[tic]; P = r['Period (days)']; t0 = r['Epoch (BJD)'] - 2457000; T = r['Duration (hours)'] / 24; d = r['Depth (ppm)'] * 1e-6
    ap = json.load(open('searches/TTS-0312/data/aperture.json'))[str(tic)]
    # use the real run's depth as planted size
    d3 = ap['3x3_early'][0]; T_ = T; ratio = .15
    cuts = lc.tesscut(tic, sectors=early + late, size=15, workers=2)
    L = data.load(tic); t, f, s = tr.prep(L)
    sets = {'spoc': (t, f, s)}
    ts, fs, ss = [], [], []
    for sec in early + late:
        p = hk.photometry_file(cuts[sec], half=1); k = (p['quality'] == 0) & np.isfinite(p['flux'])
        ts.append(p['time'][k]); fs.append(p['flux'][k] / np.nanmedian(p['flux'][k])); ss.append(np.full(k.sum(), sec))
    sets['3x3'] = (np.concatenate(ts), np.concatenate(fs), np.concatenate(ss))
    rec = {}
    for nm, (tt, ff, sc) in sets.items():
        m = np.isin(sc, early + late); tt, ff, sc = tt[m], ff[m], sc[m]
        diffs = []
        for shift in (.31, .5, .69):
            ph = (tt - t0 + .5 * P) % P - .5 * P; keep = np.abs(ph) > 1.2 * T
            t2, f2, s2 = tt[keep], ff[keep], sc[keep]
            t0n = t0 + shift * P; phn = (t2 - t0n + .5 * P) % P - .5 * P
            mm = np.clip((.5 * T - np.abs(phn)) / (ratio * T), 0, 1); f2 = f2 * (1 - d3 * mm)
            e_ = fit_depth(t2[np.isin(s2, early)], f2[np.isin(s2, early)], s2[np.isin(s2, early)], t0n, P, T, ratio, d3)
            l_ = fit_depth(t2[np.isin(s2, late)], f2[np.isin(s2, late)], s2[np.isin(s2, late)], t0n, P, T, ratio, d3)
            if e_ and l_: diffs.append(dict(frac=(l_[0] - e_[0]) / e_[0], sigma=(l_[0] - e_[0]) / np.hypot(e_[1], l_[1])))
        rec[nm] = diffs
    out[str(tic)] = rec
    print(tic, {k: [(round(x['frac'] * 100, 1), round(x['sigma'], 1)) for x in v] for k, v in rec.items()}, flush=True)
json.dump(out, open('searches/TTS-0312/data/aperture_control.json', 'w'), indent=1, default=float)
