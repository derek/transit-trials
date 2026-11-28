import numpy as np, glob, sys
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
import etv

STARS = {53820968: (103.678071, -28.948485, 4.992027), 64143368: (106.425322, -27.285894, 6.620050)}

EPH = {53820968: (2202.2611, 0.10, 0.5), 64143368: (2203.9767, 0.147, 0.523)}

def phot(tic, rad=1.6):
    ra, dec, P = STARS[tic]
    T = []; F = []; E = []; S = []
    for fn in sorted(glob.glob(f'/home/user/work/cut/c_{tic}_s*.fits'), key=lambda x: int(x.split('_s')[-1][:-5])):
        sec = int(fn.split('_s')[-1][:-5])
        h = fits.open(fn); d = h[1].data; w = WCS(h[2].header)
        t = d['TIME']; fl = d['FLUX']
        q = (d['QUALITY'] == 0) & np.isfinite(t) & np.all(np.isfinite(fl), axis=(1, 2))
        t = t[q]; fl = fl[q]
        px, py = w.world_to_pixel(SkyCoord(ra * u.deg, dec * u.deg))
        yy, xx = np.mgrid[:fl.shape[1], :fl.shape[2]]
        r = np.hypot(xx - float(px), yy - float(py))
        ap = r < rad
        bkgm = r > 5
        bkg = np.median(fl[:, bkgm], axis=1)
        f = fl[:, ap].sum(axis=1) - bkg * ap.sum()
        med = np.median(f)
        f = f / med
        # error from scatter of point-to-point
        e = np.full_like(f, 1.4826 * np.median(np.abs(np.diff(f))) / np.sqrt(2))
        T.append(t); F.append(f); E.append(e); S.append(np.full(len(t), sec))
    return [np.concatenate(x) for x in (T, F, E, S)]

def run(tic):
    t, f, e, s = phot(tic)
    ra, dec, P = STARS[tic]
    # rough t0 from BLS
    t0, dur, soff = EPH[tic]
    half = dur * 0.75
    out = {}
    for lab, off in (('p', 0.0), ('s', soff)):
        # secondary location: search offset
        mm = etv.measure(t, f, e, P, t0, half, off)
        if mm is None: print(lab, 'none'); continue
        o, tpl = mm
        c, oc, good = etv.refine(o, P, t0 + off * P)
        mm = etv.measure(t, f, e, c[1], c[0] - off * c[1], half, off)
        o, tpl = mm
        c, oc, good = etv.refine(o, c[1], c[0])
        sec = np.array([s[np.argmin(np.abs(t - x))] for x in o[:, 1]])
        out[lab] = (o, oc, good, sec, c)
        print(lab, 'N', good.sum(), 'P', c[1], 'depth', np.median(o[:, 3]), 'rms min', np.std(oc[good]) * 1440, 'mederr', np.median(o[:, 2]) * 1440)
        for sc in np.unique(sec):
            g = (sec == sc) & good
            if g.sum() == 0: continue
            wts = 1 / o[g, 2] ** 2
            print('   sec', sc, g.sum(), 'O-C %.2f +- %.2f min' % (np.average(oc[g], weights=wts) * 1440, 1440 / np.sqrt(wts.sum())), 'depth scale %.3f' % np.median(o[g, 3]))
    np.save(f'/home/user/work/etv/ffi_{tic}.npy', np.array(out, dtype=object), allow_pickle=True)
    return out

if __name__ == '__main__':
    run(int(sys.argv[1]))
