"""Direct fit of Trinity's timing orbit (P, e, omega, T_peri, a1 sin i fixed from TTS-0029) to DR4's per-pass positions.
Unknowns: tilt i, node Omega (grid), and k = m3/M - l3 (linear, signed), plus the 5 ordinary star parameters (linear).
Models compared on the same passes: (0) single star, 5 params; (1) timing-orbit model, 6 linear params at the best (i, Omega);
(2) general Thiele-Innes orbit with P,e,Tp fixed to timing values (9 linear params, ignores omega).
argv: npz label. Writes ../data/fit_<label>.json"""
import sys, os, json, numpy as np
sys.path.insert(0, '/home/user/transit-trials/ops/gaia-dr4/scripts')
import bh_gb5 as G
here = os.getcwd(); os.chdir('/home/user/transit-trials/searches/TTS-0168/scripts')
sys.path.insert(0, '.'); import s01_fit as T          # timing orbit + helpers (reads TTS-0029 summary)
os.chdir(here)
d = dict(np.load(sys.argv[1])); label = sys.argv[2]
J = 2457000.0 - 2455197.5                                # BTJD = days_since_J2010 - J ... t_btjd = t + 2455197.5 - 2457000
tb = d['t'] + 2455197.5 - 2457000.0
t_ref = float(np.mean(d['t']))
s, c = np.sin(d['psi']), np.cos(d['psi']); wgt = 1/d['sig']
tt = d['t'] - t_ref
base = np.vstack([s, c, s*tt, c*tt, d['f_al']]).T
def solve(M):
    Mw = M*wgt[:, None]; yw = d['w']*wgt
    b, *_ = np.linalg.lstsq(Mw, yw, rcond=None); r = yw - Mw@b
    return float(r@r), b, Mw
chi0, b0, _ = solve(base)
def unit_model(inc, Om, m12):
    m3, a = T.masses(inc, m12, T.A_MIN*T.C_AU_MIN)
    u, rr = T.orbit_unit(tb, T.P_D, T.E, T.W, T.TP)
    N = a*rr*(np.cos(Om)*np.cos(u) - np.sin(Om)*np.sin(u)*np.cos(inc))
    Eo = a*rr*(np.sin(Om)*np.cos(u) + np.cos(Om)*np.sin(u)*np.cos(inc))
    return (s*Eo + c*N)*T.PLX, m3, a                  # along-scan mas per unit k
def grid(m12=1.9, ni=57, nO=72):
    out = []
    for inc in np.radians(np.linspace(20, 90, ni)):
        for Om in np.radians(np.linspace(0, 360, nO, endpoint=False)):
            try: col, m3, a = unit_model(inc, Om, m12)
            except ValueError: continue
            chi, b, _ = solve(np.hstack([base, col[:, None]]))
            out.append((np.degrees(inc), np.degrees(Om), float(b[5]), chi, m3, a))
    return np.array(out)
R = grid(); i = int(np.argmin(R[:, 3])); best = R[i]
# profile error on k at the best (i, Omega): delta chi2 = 1
inc, Om = np.radians(best[0]), np.radians(best[1]); col, m3, a = unit_model(inc, Om, 1.9)
_, _, Mw = solve(np.hstack([base, col[:, None]])); cov = np.linalg.inv(Mw.T@Mw); k_err = float(np.sqrt(cov[5, 5]))
# general fit: P, e, Tp fixed at the timing values, Thiele-Innes free
tp_d = T.TP - (2455197.5 - 2457000.0)
chi_gen, b_gen = G.lin_fit(d, T.P_D, T.E, tp_d, t_ref)
# quadratic (acceleration) model for reference
quad = np.hstack([base, (s*tt**2/2/365.25**2)[:, None], (c*tt**2/2/365.25**2)[:, None]])
chi_acc, b_acc, _ = solve(quad)
dof = len(d['t']) - 6
share = lambda k, m3_, m12=1.9: m3_/(m12+m3_) - k   # third star's share of the light, if k = m3/M - l3
out = dict(label=label, n_pass=int(len(d['t'])), chi2_single_star=chi0, chi2_timing_model=float(best[3]), dof_timing=int(dof),
           chi2_accel_only=chi_acc, chi2_general_fixedPeTp=chi_gen,
           best=dict(inc_deg=best[0], Omega_deg=best[1], k=best[2], k_err_dchi2_1=k_err, chi2=best[3], m3_Msun=best[4], a_rel_AU=best[5],
                     light_share_third=share(best[2], best[4])),
           mirror=dict(note='Omega+180 deg gives -k, the same chi2'),
           n_grid=int(len(R)), n_cells_within_dchi2_4=int((R[:, 3] < best[3]+4).sum()))
# best k on each sign branch with its own best (i, Omega)
for sg in (1, -1):
    m = np.sign(R[:, 2]) == sg; j = np.argmin(np.where(m, R[:, 3], 1e18)); out['branch_k%s' % ('pos' if sg > 0 else 'neg')] = dict(zip(('inc','Om','k','chi2','m3','a'), map(float, R[j])), light_share_third=share(R[j, 2], R[j, 4]))
np.save('../data/grid_%s.npy' % label, R); json.dump(out, open('../data/fit_%s.json' % label, 'w'), indent=1); print(json.dumps(out, indent=1))
