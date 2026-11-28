# TRICERATOPS FPP (patched 1.1.0; run toi-revet/TIC279475441/scripts/patch_triceratops.py first). Generalised from tri.py.
# Apertures: pixels within 1.5 px of the target in up to 3 sectors. Light curve: SPOC if present else QLP, detrended,
# folded, 10-min phase bins, +-max(0.25 d, 2 durations). usage: s_tri.py <TIC> [seed]. Log must not contain
# "No field-star population available" (then the FPP is unmeasured).
import sys, numpy as np, warnings; warnings.filterwarnings('ignore')
from common import *
import triceratops.triceratops as tr
tic = int(sys.argv[1]); seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1; np.random.seed(seed)
tg = target(tic); P, T0, D = tg['P'], tg['T0'], tg['dur_h'] / 24
src = 'tess-spoc' if detrended(tic, 'tess-spoc') is not None else 'qlp'
z = detrended(tic, src); allsec = sorted(set(int(s) for s in z['sector']))
secs = [allsec[0], allsec[len(allsec) // 2], allsec[-1]] if len(allsec) >= 3 else allsec
T = tr.target(ID=tic, sectors=np.array(secs), search_radius=10)
print(T.stars[['ID', 'Tmag', 'Teff', 'rad', 'mass', 'plx', 'sep (arcsec)']].head(10).to_string())
print('TESScut sectors obtained:', len(T.pix_coords), 'of', len(secs))
if len(T.pix_coords) == 0:
    save(tic, f'tri_s{seed}.json', dict(outcome='unmeasured', reason='no TESScut for TRICERATOPS')); sys.exit()
aps = []
for i in range(len(T.pix_coords)):
    tx, ty = T.pix_coords[i][0]; cx, cy = int(np.floor(tx + 0.5)), int(np.floor(ty + 0.5))
    aps.append(np.array([[cx + dx, cy + dy] for dx in range(-2, 3) for dy in range(-2, 3) if np.hypot(cx + dx - tx, cy + dy - ty) < 1.5]))
b = load(tic, 'basic.json')[src]['all']['depth_ppm'] * 1e-6
T.calc_depths(tdepth=b, all_ap_pixels=aps)
print(T.stars[['ID', 'sep (arcsec)', 'tdepth']].head(10).to_string())
t, f = z['t'], z['f']; W = max(0.25, 2 * D)
x = phase(t, P, T0); m = np.abs(x) < W; xx = x[m]; ff = f[m]; sd = np.std(ff[np.abs(xx) > 0.8 * D])
bb = np.round(xx / 0.007); _, iv = np.unique(bb, return_inverse=True); cc = np.bincount(iv)
xb = np.bincount(iv, xx) / cc; fb = np.bincount(iv, ff) / cc; eb = sd / np.sqrt(cc)
T.calc_probs(time=xb, flux_0=fb, flux_err_0=float(np.median(eb)), P_orb=P, parallel=True)
print('FPP', T.FPP, 'NFPP', T.NFPP, flush=True)
pr = T.probs.sort_values('prob', ascending=False); print(pr.head(12)[['ID', 'scenario', 'prob']].to_string())
pr.to_csv(os.path.join(wdir(tic), f'tri_probs_s{seed}.csv'), index=False)
save(tic, f'tri_s{seed}.json', dict(FPP=float(T.FPP), NFPP=float(T.NFPP), seed=seed, src=src, sectors_requested=secs, n_sectors_obtained=len(T.pix_coords), depth_used=b))
