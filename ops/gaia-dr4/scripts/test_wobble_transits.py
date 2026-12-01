"""Self-test of the TESS transit-window check (wobble_transits.py), 2026-11-30, before DR4. Go-red rules:
 1. an edge-on orbit gets P_geo near 1 and a face-on orbit P_geo 0 (no windows);
 2. a fake TESS light curve with a 1% x 4 h dip planted inside a predicted window -> lead;
    the same light curve without the dip -> no lead; a dip planted OUTSIDE every window -> no lead at the window;
 3. a light curve with no points in the window, or an empty one -> unmeasured (never 'no dip').
Run: python3 -I test_wobble_transits.py"""
import sys, numpy as np
sys.path.insert(0, '/mnt/project-files/discovery-gaia-dr4/scripts')
import yaml
import wobble_gates as W, wobble_transits as X
for f in ('giants/prereg_gp_v1.yaml', 'browndwarfs/prereg_bd_v1.yaml'):
    pre = yaml.safe_load(open('/mnt/project-files/discovery-gaia-dr4/' + f))['transit_check']['numbers']
    assert pre == X.TC, (f, pre, X.TC)


def ti(a0, i, w, O):
    i, w, O = np.radians([i, w, O])
    A = a0 * (np.cos(w) * np.cos(O) - np.sin(w) * np.sin(O) * np.cos(i))
    B = a0 * (np.cos(w) * np.sin(O) + np.sin(w) * np.cos(O) * np.cos(i))
    F = -a0 * (np.sin(w) * np.cos(O) + np.cos(w) * np.sin(O) * np.cos(i))
    G = -a0 * (np.sin(w) * np.sin(O) - np.cos(w) * np.cos(O) * np.cos(i))
    return A, B, F, G


def star(inc):
    A, B, F, G = ti(0.40, inc, 40.0, 110.0)
    s = dict(a_thiele_innes=A, b_thiele_innes=B, f_thiele_innes=F, g_thiele_innes=G, period=700.0, period_error=0.5,
             parallax=50.0, parallax_error=0.02, t_periastron=3000.0, t_periastron_error=0.5, eccentricity=0.1,
             eccentricity_error=0.01, mass_flame=0.4, mass_flame_lower=0.38, mass_flame_upper=0.42, radius_flame=0.4)
    for k in ('a', 'b', 'f', 'g'):
        s[f'{k}_thiele_innes_error'] = 1e-5
    return s


mass = dict(m1=0.4, med=3.0)
edge = X.windows(star(90.0), mass, now_btjd=3500.0)
face = X.windows(star(20.0), mass, now_btjd=3500.0)
pe = max(c['P_geo'] for c in edge['conj'].values()); pf = max(c['P_geo'] for c in face['conj'].values())
assert pe > 0.9 and pf == 0.0 and not any(c['windows'] for c in face['conj'].values()), (pe, pf)
wins = [w for c in edge['conj'].values() for w in c['windows']]
assert wins, edge
print(f'1. edge-on P_geo {pe:.2f}, face-on {pf:.2f}; {len(wins)} TESS-era windows: OK')
w = wins[0]; mid = (w['btjd_lo'] + w['btjd_hi']) / 2
rs = np.random.default_rng(0)
t = np.arange(mid - 13, mid + 13, 2 / 1440.0)
f = 1 + rs.normal(0, 0.002, len(t))
fd = f.copy(); fd[np.abs(t - mid) < 2 / 24] -= 0.01
r1 = X.dip_check(t, fd, w); r0 = X.dip_check(t, f, w)
far = f.copy(); far[np.abs(t - (mid + 10)) < 2 / 24] -= 0.01
r2 = X.dip_check(t, far, w)
assert r1['lead'] and not r0['lead'] and not r2['lead'], (r1, r0, r2)
print(f"2. planted dip SNR {r1['snr']:.1f} > null max {r1['null_max']:.1f} -> lead; no dip SNR {r0['snr']:.1f} -> none; "
      f"dip outside window -> none: OK")
gap = (t < w['btjd_lo'] - 1) | (t > w['btjd_hi'] + 1)
r3 = X.dip_check(t[gap], f[gap], w); r4 = X.dip_check([], [], w)
assert r3['status'] == 'unmeasured' and r4['status'] == 'unmeasured', (r3, r4)
r5 = X.windows({k: v for k, v in star(90.0).items() if k != 't_periastron'}, mass, 3500.0)
assert r5['status'] == 'unmeasured'
print('3. no data in window / empty light curve / missing t_periastron -> unmeasured: OK')
print('test_wobble_transits: OK')
