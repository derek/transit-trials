"""Noise ceiling ("null") for the timing search: copy the star's own primary eclipse into
quiet parts of its own light curve at strictly constant period, then time the copies with
exactly the same code. Any wobble measured on the copies is noise or systematics.
mode 'sample': one quiet phase per star (sets the shortlist cutoff for the whole sample).
mode 'ceiling': 12 quiet phases for one star (the 5x rule of step 8)."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, '/root/work3/scripts'); import etv2 as E, run_star as R

def quiet_phases(P, half, sec_phase, n):
    hw = half / P; bad = [0.0] + ([sec_phase] if np.isfinite(sec_phase) else [])
    cand = []
    for p in np.linspace(0, 1, 400, endpoint=False):
        if all(min(abs(p - b) % 1, 1 - abs(p - b) % 1) > 3 * hw for b in bad): cand.append(p)
    if not cand: return []
    idx = np.linspace(0, len(cand) - 1, n + 2)[1:-1].astype(int) if n > 1 else [len(cand) // 2]
    return [cand[i] for i in idx]

def fake_lc(t, f, e, s, P, T0, half, tpl, ph, sec_phase):
    tx, ty = tpl
    x = ((t - T0) / P + 0.5) % 1 - 0.5
    real = np.abs(x * P) < 2 * half
    if np.isfinite(sec_phase):
        xs = ((t - T0 - sec_phase * P) / P + 0.5) % 1 - 0.5; real |= np.abs(xs * P) < 2 * half
    tf = T0 + ph * P
    xf = (((t - tf) / P + 0.5) % 1 - 0.5) * P
    model = np.interp(xf, tx, ty, left=1.0, right=1.0)
    k = ~real
    return t[k], (f * model)[k], e[k], s[k], tf

def one(tic, ph, d, base):
    t, f, e, s = d[:4]
    P = base['P_used']; T0 = base['p_T0']; half = base['half_used']; tpl = base['tpl']
    tt, ff, ee, ss, tf = fake_lc(t, f, e, s, P, T0, half, tpl, ph, base['sec_phase'])
    tm = E.time_eclipse(tt, ff, ee, ss, P, tf, half)
    if tm is None: return None
    b = E.binned(tm['out'][:, 1], tm['oc'], tm['out'][:, 2], tm['sec'], tm['good'])
    if len(b) < 5: return None
    cm = E.chi_models(b[:, 1], b[:, 2] * 1440, b[:, 3] * 1440)
    cm['score'] = cm['chi_lin'] - cm['chi_sin']; cm['phase'] = ph
    return cm

def base_of(tic):
    S = pd.read_csv('/root/work3/etv_summary.csv').set_index('tic')
    r = S.loc[tic]; z = np.load(f'/root/work3/etv/{tic}.npz')
    p = z['p']
    half = min(r.half_d, 0.12 * r.P_used)
    # T0 of the primary at cycle 0 from the timing ephemeris
    k, T = p[:, 0], p[:, 1]; c = np.polyfit(k, T, 1)
    return dict(P_used=c[0], p_T0=c[1], half_used=half, tpl=z['p_tpl'], sec_phase=r.sec_phase if r.sec_snr > 10 else np.nan)

def run(tic, n=1):
    b = base_of(tic); d = E.load(tic)
    out = []
    for ph in quiet_phases(b['P_used'], b['half_used'], b['sec_phase'], n):
        try: cm = one(tic, ph, d, b)
        except Exception as ex: cm = None
        if cm: cm['tic'] = int(tic); out.append(cm)
    return out

if __name__ == '__main__':
    print(json.dumps(run(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 12), default=float, indent=0))
