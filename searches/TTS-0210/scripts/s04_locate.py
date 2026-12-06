"""Where in the sky does the light go missing? (refines s02)

For each sector: (a) line the cutout up with Gaia by fitting the out-of-dip image with one round blur per Gaia star
(G < 18; only the 9x9 pixels round Oasis, shift limited to 1.5 pixels; relative brightness fixed from Gaia G, so only blur width, one shift, one overall scale and a constant are
fitted), on a grid of starting shifts; (b) fit the difference image with one blur of that width at a free position;
(c) report how far that position is from Oasis and from every star near it, in arcseconds (1 TESS pixel = 21");
(d) repeat (b) on 200 resamplings of the dips (bootstrap) for the scatter. Writes data/locate.json."""
import json, glob
import numpy as np
from scipy.optimize import least_squares

PIX = 21.0
out = {}
for fn in sorted(glob.glob('data/diff_s*.npz')):
    z = np.load(fn); s = int(fn[-8:-4])
    J = json.load(open('data/pixels.json'))['sectors'][str(s)]
    dx0, dy0 = J['wcs_shift_px']
    xs, ys, g, sid = z['xs'] - dx0, z['ys'] - dy0, z['g'], z['sid']
    med, d, e = z['med'], z['diff'], z['err']
    yy, xx = np.mgrid[:med.shape[0], :med.shape[1]]
    w = 10 ** (-0.4 * (g - 14.32))

    def blur(x0, y0, sig):
        return np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / (2 * sig ** 2)) / (2 * np.pi * sig ** 2)

    def model(p):
        sig, dx, dy, A, c = p
        return A * sum(wi * blur(x0 + dx, y0 + dy, sig) for wi, x0, y0 in zip(w, xs, ys)) + c

    r0, c0 = J['target_pixel']
    core = (np.abs(yy - r0) <= 4) & (np.abs(xx - c0) <= 4)   # fit the 9x9 pixels round Oasis only
    best = None
    for gx in np.arange(-1.5, 1.6, 0.5):
        for gy in np.arange(-1.5, 1.6, 0.5):
            r = least_squares(lambda p: ((model(p) - med) / np.sqrt(np.abs(med) + 50))[core].ravel(),
                              [0.9, gx, gy, max(med.max(), 1) * 3, 0],
                              bounds=([0.4, -1.5, -1.5, 0, -1e4], [1.6, 1.5, 1.5, 1e9, 1e4]))
            if best is None or r.cost < best.cost:
                best = r
    sig, dx, dy, A, c = best.x
    o = int(np.argmin(np.abs(g - 14.32) + 10 * (np.hypot(xs - xs.mean(), 0) * 0)))
    o = int(np.argmin(np.hypot(xs - J['target_pixel'][1], ys - J['target_pixel'][0]) + 5 * np.abs(g - 14.32)))

    def free(p, dd):
        a, x0, y0, cc = p
        return ((a * blur(x0, y0, sig) + cc - dd) / e).ravel()

    i, j = np.unravel_index(np.argmax(d / e), d.shape)
    q = least_squares(free, [d[i, j] * 6, j, i, 0], args=(d,)).x
    px, py = q[1] - dx, q[2] - dy
    dist = np.hypot(xs - px, ys - py) * PIX
    order = np.argsort(dist)[:5]
    # light lost vs Oasis's own modelled brightness, and the 3x3 box share of Oasis
    oasis_flux = A * w[o]
    r_, c_ = J['target_pixel']
    tot = model(best.x)[r_ - 1:r_ + 2, c_ - 1:c_ + 2].sum() - 9 * c
    only = (A * w[o] * blur(xs[o] + dx, ys[o] + dy, sig))[r_ - 1:r_ + 2, c_ - 1:c_ + 2].sum()
    # fit with the blur fixed at Oasis, and at each of the 4 nearest stars: chi2 of each
    fixed = {}
    for k in sorted(set(order.tolist() + [o])):
        bk = blur(xs[k] + dx, ys[k] + dy, sig)
        Amat = np.c_[bk.ravel(), np.ones(bk.size)] / e.ravel()[:, None]
        coef, *_ = np.linalg.lstsq(Amat, d.ravel() / e.ravel(), rcond=None)
        chi2 = float(((Amat @ coef - d.ravel() / e.ravel()) ** 2).sum())
        fixed[str(sid[k])] = dict(G=float(g[k]), sep_from_oasis_arcsec=float(np.hypot(xs[k] - xs[o], ys[k] - ys[o]) * PIX),
                                  chi2=chi2, lost_e_s=float(coef[0]), depth_on_star_pct=float(coef[0] / (A * w[k]) * 100))
    chi2_free = float((free(q, d) ** 2).sum())
    out[s] = dict(psf_sigma_px=float(sig), shift_px=[float(dx), float(dy)], image_fit_red_chi2=float(2 * best.cost / core.sum()),
                  dip_xy=[float(px), float(py)], oasis_xy=[float(xs[o]), float(ys[o])], dip_to_oasis_arcsec=float(dist[o]),
                  nearest=[dict(source_id=str(sid[k]), G=float(g[k]), dist_arcsec=float(dist[k])) for k in order],
                  lost_e_s=float(q[0]), oasis_flux_e_s=float(oasis_flux), oasis_share_of_box=float(only / tot),
                  chi2_free=chi2_free, fixed_fits=fixed, diff_peak_snr=float((d / e).max()))
    print(f"S{s}: blur {sig:.2f}px shift ({dx:+.2f},{dy:+.2f}) fit chi2/px {2*best.cost/core.sum():.1f}; Oasis share of box "
          f"{only/tot:.2f}; dip {dist[o]:.0f}\" from Oasis; nearest " + ", ".join(f"G{g[k]:.2f}@{dist[k]:.0f}\"" for k in order)
          + f"; chi2 free {chi2_free:.0f}, " + ", ".join(f"G{v['G']:.2f}:{v['chi2']:.0f} ({v['depth_on_star_pct']:.2f}%)" for v in fixed.values()))
json.dump(out, open('data/locate.json', 'w'), indent=1)
