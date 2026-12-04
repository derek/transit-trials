"""Trinity (TIC 167304040): does Gaia DR4's acceleration fit the 16-year orbit from eclipse timing?
Sky-plane photocentre motion predicted from the timing orbit (P, e, omega, T_peri, a1 sin i from TTS-0029),
unknowns: tilt i, node angle Omega, and k = m3/M - l3 (how much of the pull the photocentre follows).
Compares to DR4 JerkColour (acceleration + its derivative). Run: python3 s01_fit.py [--mc N]"""
import json, sys, numpy as np
from scipy.optimize import brentq
rng = np.random.default_rng(1)
S = json.load(open('../../TTS-0029/data/tic167304040/summary.json'))['best']
P_D = S['P2_yr']*365.25            # days
A_MIN, E, W, TP = S['A_min'], S['e'], S['omega_rad'], S['Tperi_btjd']
C_AU_MIN = 299792.458*60/1.495978707e8   # AU light-travel in one minute
# DR4 JerkColour row (cases/TTC-0005/gaia_dr4/t_nss_acceleration_astro.csv), mas/yr^2 and mas/yr^3
OBS = dict(aE=(-0.0874833059807223, 0.008438609), aN=(-0.0280149572298089, 0.0068683713),
           jE=(-0.0840248049640013, 0.016144117), jN=(0.0024553908863021, 0.015889483))
PLX = 1.472555035833654            # mas
T_REF_BTJD = (2017.5-2000)*365.25 + 2451545.0 - 2457000.0
WIN = (T_REF_BTJD - 2.75*365.25, T_REF_BTJD + 2.75*365.25)  # DR4: 66 months about the reference epoch

def kepler(M, e):
    M = np.mod(M, 2*np.pi); Ea = M.copy()
    for _ in range(40): Ea = Ea - (Ea - e*np.sin(Ea) - M)/(1 - e*np.cos(Ea))
    return Ea
def orbit_unit(t, P, e, w, tp):
    """relative orbit (pair minus third star) in units of a_rel: returns (u=v+w, r/a)"""
    Ea = kepler(2*np.pi*(t-tp)/P, e)
    v = 2*np.arctan2(np.sqrt(1+e)*np.sin(Ea/2), np.sqrt(1-e)*np.cos(Ea/2))
    return v + w, 1 - e*np.cos(Ea)
def masses(inc, m12, asini):
    """third-star mass from the timing mass function; relative semi-major axis from Kepler's third law (AU)"""
    f = asini**3/(P_D/365.25)**2
    s = np.sin(inc)
    g = lambda m3: (m3*s)**3/(m12+m3)**2 - f
    m3 = brentq(g, 1e-3, 50)
    a_rel = ((m12+m3)*(P_D/365.25)**2)**(1/3)
    return m3, a_rel
def cubic_coeffs(inc, Om, m12, P, e, w, tp, asini, nt=240):
    """acceleration/jerk (per unit k) of the photocentre as the DR4 9-parameter model would fit over the 66-month window"""
    m3, a = masses(inc, m12, asini)
    t = np.linspace(WIN[0], WIN[1], nt)
    u, rr = orbit_unit(t, P, e, w, tp)
    N = a*rr*(np.cos(Om)*np.cos(u) - np.sin(Om)*np.sin(u)*np.cos(inc))
    Eo = a*rr*(np.sin(Om)*np.cos(u) + np.cos(Om)*np.sin(u)*np.cos(inc))
    tau = (t - T_REF_BTJD)/365.25
    X = np.vstack([np.ones_like(tau), tau, tau**2/2, tau**3/6]).T
    out = []
    for comp in (Eo, N):
        c, *_ = np.linalg.lstsq(X, comp*PLX, rcond=None)   # AU -> mas at the star's parallax
        out.append(c)
    (cE, cN) = out
    return np.array([cE[2], cN[2], cE[3], cN[3]]), m3, a     # aE, aN, jE, jN per unit k (mas/yr^2, mas/yr^3)
SIG = np.array([OBS[k][1] for k in ('aE','aN','jE','jN')]); Y = np.array([OBS[k][0] for k in ('aE','aN','jE','jN')])
def best_k(vec):
    w = 1/SIG**2
    k = np.sum(w*vec*Y)/np.sum(w*vec*vec)
    chi2 = np.sum(((Y - k*vec)/SIG)**2)
    return k, chi2
def grid(m12=1.9, P=P_D, e=E, w=W, tp=TP, A=A_MIN, ni=60, nO=72):
    asini = A*C_AU_MIN
    res = []
    for inc in np.radians(np.linspace(20, 90, ni)):
        for Om in np.radians(np.linspace(0, 360, nO, endpoint=False)):
            try: vec, m3, a = cubic_coeffs(inc, Om, m12, P, e, w, tp, asini)
            except ValueError: continue
            k, chi2 = best_k(vec)
            res.append((np.degrees(inc), np.degrees(Om), k, chi2, m3, a))
    return np.array(res)
if __name__ == '__main__':
    R = grid()
    np.save('../data/grid_nominal.npy', R)
    i = np.argmin(R[:, 3]); print('best (i, Omega, k, chi2, m3, a_rel):', R[i])
    print('chi2 min', R[:,3].min(), ' number of grid cells within dchi2<4:', int((R[:,3] < R[:,3].min()+4).sum()))
