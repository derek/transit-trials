"""Injection recovery: copy the star's own eclipse into its quiet data at times that follow a sine wobble
(amplitude A minutes, period P2 days), time the copies with the same code and see if the wobble comes back.
Sizes: full, half, quarter of the measured wobble."""
import sys, json, numpy as np
sys.path.insert(0, '/root/work3/scripts'); import etv2 as E, null as N

def fake_wobble(t, f, e, s, P, T0, half, tpl, ph, sec_phase, A_min, P2, phi0):
    tx, ty = tpl
    x = ((t - T0) / P + 0.5) % 1 - 0.5
    real = np.abs(x * P) < 2 * half
    if np.isfinite(sec_phase):
        xs = ((t - T0 - sec_phase * P) / P + 0.5) % 1 - 0.5; real |= np.abs(xs * P) < 2 * half
    tf = T0 + ph * P
    delay = A_min / 1440 * np.sin(2 * np.pi * t / P2 + phi0)
    xf = (((t - delay - tf) / P + 0.5) % 1 - 0.5) * P
    model = np.interp(xf, tx, ty, left=1.0, right=1.0)
    k = ~real
    return t[k], (f * model)[k], e[k], s[k], tf

def run(tic, A_min, P2, phases=3):
    b = N.base_of(tic); d = E.load(tic); t, f, e, s = d[:4]
    out = []
    for frac in (1.0, 0.5, 0.25):
        for i, ph in enumerate(N.quiet_phases(b['P_used'], b['half_used'], b['sec_phase'], phases)):
            tt, ff, ee, ss, tf = fake_wobble(t, f, e, s, b['P_used'], b['p_T0'], b['half_used'], b['tpl'], ph, b['sec_phase'], frac * A_min, P2, 1.3 * i)
            tm = E.time_eclipse(tt, ff, ee, ss, b['P_used'], tf, b['half_used'])
            if tm is None: out.append(dict(frac=frac, phase=ph, ok=False)); continue
            bb = E.binned(tm['out'][:, 1], tm['oc'], tm['out'][:, 2], tm['sec'], tm['good'])
            cm = E.chi_models(bb[:, 1], bb[:, 2] * 1440, bb[:, 3] * 1440)
            ok = abs(cm['A_sin'] / (frac * A_min) - 1) < 0.3 and abs(np.log(cm['P_sin'] / P2)) < np.log(1.2)
            out.append(dict(frac=frac, phase=ph, A_in=frac * A_min, A_out=cm['A_sin'], P_in=P2, P_out=cm['P_sin'], ok=bool(ok)))
    return out

if __name__ == '__main__':
    print(json.dumps(run(int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])), default=float))
