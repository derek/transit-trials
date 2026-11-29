"""Step 7: the eclipse shapes. Two limb-darkened spheres on a circular orbit (the second eclipse is placed at its
own measured time, so a slightly oval orbit does not matter for the shape), fitted to the two average eclipse
shapes from times.py (data/template_main.csv, template_second.csv: medians of every 2-minute eclipse folded on
its own measured time). Free: (R1 + R2)/a, R2/R1, cos i, surface-brightness ratio J, and extra light L3 (as a
share of the pair's light). Then the same fit with the extra light held at 0, 0.1, 0.2, ... to see how much
extra light the shapes allow: this is the check for a bright versus a dim third star.
The drawn stars in the orbit player use these numbers. Usage: shape.py waltz|beacon"""
from common import *
from scipy.optimize import least_squares

s = star(sys.argv[1])
P = s['P']
LD = {'waltz': (0.45, 0.20), 'beacon': (0.30, 0.25)}[s['key']]       # TESS band, ~4700 K and ~6500 K
NR = 150


def blocked(dist, rf, rb):
    rho = (np.arange(NR) + 0.5) / NR * rb; drho = rb / NR
    mu = np.sqrt(1 - (rho / rb) ** 2); I = 1 - LD[0] * (1 - mu) - LD[1] * (1 - mu) ** 2
    tot = np.sum(I * 2 * np.pi * rho * drho)
    D = dist[:, None]; R = rho[None, :]
    with np.errstate(invalid='ignore', divide='ignore'):
        cosv = (R ** 2 + D ** 2 - rf ** 2) / (2 * R * D)
        frac = np.where(D + R <= rf, 1.0, np.where((R >= D + rf) | (D >= R + rf), 0.0, np.arccos(np.clip(cosv, -1, 1)) / np.pi))
    return np.sum(frac * I * 2 * np.pi * R * drho, axis=1) / tot


def model(p, dt, which):
    rs, k, ci, J, L3 = p
    r1 = rs / (1 + k); r2 = rs * k / (1 + k)
    ph = 2 * np.pi * dt / P
    sep = np.hypot(np.sin(ph), ci * np.cos(ph))
    L1, L2 = 1.0, J * k * k
    if which == 'main': fl = L1 * (1 - blocked(sep, r2, r1)) + L2          # star 2 in front of star 1
    else: fl = L1 + L2 * (1 - blocked(sep, r1, r2))
    return (fl + L3 * (L1 + L2)) / ((1 + L3) * (L1 + L2))


Tm = np.loadtxt(os.path.join(s['data'], 'template_main.csv'), delimiter=',', skiprows=1)
Ts = np.loadtxt(os.path.join(s['data'], 'template_second.csv'), delimiter=',', skiprows=1)
# the templates are local medians: normalise each by its own flanks (outer fifth on each side)
for A in (Tm, Ts):
    fl = np.abs(A[:, 0]) > 0.8 * np.abs(A[:, 0]).max(); A[:, 1] /= np.median(A[fl, 1])


def res(p, l3=None):
    q = list(p) if l3 is None else list(p) + [l3]
    return np.r_[model(q, Tm[:, 0], 'main') - Tm[:, 1], model(q, Ts[:, 0], 'second') - Ts[:, 1]]


best = None
for rs0 in (0.15, 0.25, 0.35, 0.5):
    for k0 in (0.3, 0.6, 0.9):
        for ci0 in (0.02, 0.1, 0.2):
            for L30 in (0.0, 0.3):
                try:
                    r = least_squares(res, [rs0, k0, ci0, 0.5, L30], bounds=([0.02, 0.05, 0, 0.001, 0], [0.9, 2.0, 0.6, 3, 5]))
                except Exception:
                    continue
                if best is None or r.cost < best.cost: best = r
sig = np.sqrt(2 * best.cost / (len(best.fun) - 5))
profile = []
for l3 in (0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.8):
    rr = least_squares(lambda p: res(p, l3), best.x[:4], bounds=([0.02, 0.05, 0, 0.001], [0.9, 2.0, 0.6, 3]))
    profile.append(dict(L3=l3, dchi2=float((2 * rr.cost - 2 * best.cost) / sig ** 2), rs=float(rr.x[0]), k=float(rr.x[1]),
                        incl_deg=float(np.degrees(np.arccos(rr.x[2]))), J=float(rr.x[3])))
p = best.x
out = dict(star=s['name'], limb_darkening=LD, rs=float(p[0]), k=float(p[1]), cos_i=float(p[2]), incl_deg=float(np.degrees(np.arccos(p[2]))),
           J=float(p[3]), L3=float(p[4]), rms=float(sig), depth_main=float(1 - Tm[:, 1].min()), depth_second=float(1 - Ts[:, 1].min()),
           model_depth_main=float(1 - model(p, np.array([0.0]), 'main')[0]), model_depth_second=float(1 - model(p, np.array([0.0]), 'second')[0]),
           L3_profile=profile,
           note=('dchi2 uses the best fit\'s own scatter as the error of each template point. Template points are medians of '
                 'hundreds of eclipses and neighbouring points share data, so dchi2 is a guide, not a formal probability. '
                 'Extra light and the tilt trade off for partial eclipses.'))
dump(out, os.path.join(s['data'], 'shape.json'))
print(json.dumps({k: v for k, v in out.items() if k != 'note'}, indent=0, default=float))
