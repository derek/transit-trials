"""What Gaia should see. For a parameter set: run the three-star model over Gaia's observing years and compute
(a) DR3 back-check: curvature (acceleration) and change of curvature (jerk) of the light-centre track over the DR3
    window (25 Jul 2014 - 28 May 2017), from a plain cubic fit, as in Gaia's 'Acceleration9' solution; only
    rotation-free numbers are compared (the orbit's turn on the sky is unknown from eclipses);
(b) DR4 forecast (25 Jul 2014 - 20 Jan 2020): the period and shape of the pair's orbit round the system centre,
    the size of the light-centre loop and the swing in the pair's mean radial velocity.
beta = third star's share of the light in Gaia's band: unknown (brightness.py vs fit_l3.py), so 0, 0.15 and 0.30.
Usage: gaia.py <param json> ...    (summary.py runs it over the sampled parameter sets)"""
from common import *
AUD = 1731.45683     # km/s per AU/day
PLX = 3.473408       # mas (Gaia DR3 acceleration solution)
OBS = dict(acc=float(np.hypot(1.0067625, 1.5726073)), acc_err=0.08, jerk=float(np.hypot(7.4186581, 12.8965415)), jerk_err=0.35,
           acc_jerk_angle=float(np.degrees(np.arccos((1.0067625*-7.4186581+1.5726073*-12.8965415)/(np.hypot(1.0067625, 1.5726073)*np.hypot(7.4186581, 12.8965415))))))
def track(p, times):
    sim, d = PD.build([p[n] for n in N]); res = np.zeros((len(times), 5)); s2 = sim.copy()
    for j in np.argsort(times):
        if times[j] < PD.TREF: continue
        sim.integrate(times[j]); a, b, c = sim.particles[0], sim.particles[1], sim.particles[2]; mt = a.m+b.m
        res[j] = [(a.m*a.x+b.m*b.x)/mt, (a.m*a.y+b.m*b.y)/mt, c.x, c.y, (a.m*a.vz+b.m*b.vz)/mt]
    for j in np.argsort(-times):
        if times[j] >= PD.TREF: continue
        s2.integrate(times[j]); a, b, c = s2.particles[0], s2.particles[1], s2.particles[2]; mt = a.m+b.m
        res[j] = [(a.m*a.x+b.m*b.x)/mt, (a.m*a.y+b.m*b.y)/mt, c.x, c.y, (a.m*a.vz+b.m*b.vz)/mt]
    return res
def predict(p, betas=(0.0, 0.15, 0.30)):
    out = {}
    t3 = np.linspace(-136.5, 901.5, 400); r3 = track(p, t3); ty = (t3-389.0)/365.25
    A = np.vstack([np.ones_like(ty), ty, ty**2/2, ty**3/6]).T
    for b in betas:
        X = ((1-b)*r3[:, 0]+b*r3[:, 2])*PLX; Y = ((1-b)*r3[:, 1]+b*r3[:, 3])*PLX
        cx, *_ = np.linalg.lstsq(A, X, rcond=None); cy, *_ = np.linalg.lstsq(A, Y, rcond=None)
        acc = np.hypot(cx[2], cy[2]); jerk = np.hypot(cx[3], cy[3])
        out[f'dr3_beta{b:.2f}'] = dict(acc=float(acc), jerk=float(jerk), acc_jerk_angle=float(np.degrees(np.arccos((cx[2]*cx[3]+cy[2]*cy[3])/(acc*jerk)))))
    t4 = np.linspace(-136.5, 1868.5, 3000); r4 = track(p, t4)
    rv = -r4[:, 4]*AUD                                   # pair's mean radial velocity (km/s, + = receding; observer on +z)
    sep = np.hypot(r4[:, 2]-r4[:, 0], r4[:, 3]-r4[:, 1])  # sky-projected third-star-to-pair separation (AU)
    # apparent period: mean spacing of radial-velocity maxima over DR4's span (parabola-refined)
    i = np.where((rv[1:-1] > rv[:-2]) & (rv[1:-1] > rv[2:]))[0]+1
    tm = [t4[k]+0.5*(t4[1]-t4[0])*(rv[k-1]-rv[k+1])/(rv[k-1]-2*rv[k]+rv[k+1]) for k in i]
    Papp = float(np.mean(np.diff(tm))) if len(tm) > 1 else float('nan')
    ar = np.hypot(r4[:, 0]-r4[:, 0].mean(), r4[:, 1]-r4[:, 1].mean())
    tot = p['m1']+p['m2']+p['m3']
    for b in betas:
        X = (1-b)*r4[:, 0]+b*r4[:, 2]; Y = (1-b)*r4[:, 1]+b*r4[:, 3]
        # semi-major axis of the light-centre loop on the sky: half the largest extent of the (projected) ellipse
        d = np.hypot(X[:, None]-X[None, ::10], Y[:, None]-Y[None, ::10]).max()
        out[f'dr4_beta{b:.2f}'] = dict(loop_semimajor_mas=float(d/2*PLX))
    out['dr4'] = dict(apparent_period_d=Papp, rv_semi_amplitude_kms=float(np.ptp(rv)/2), rv_min_kms=float(rv.min()-rv.mean()), rv_max_kms=float(rv.max()-rv.mean()),
                      pair_orbit_semimajor_AU=float(((p['P2']/365.25)**2*tot)**(1/3)*p['m3']/tot), e2=e_w(p, '2')[0], i2=p['i2'], mutual=mutual(p),
                      rv_max_dates_btjd=[float(x) for x in tm])
    return out
if __name__ == '__main__':
    for fn in sys.argv[1:]:
        o = json.load(open(fn)); p = o.get('p', o.get('end', o)); r = predict(p)
        print(os.path.basename(fn)); print(json.dumps(r, indent=0)); print('observed DR3', OBS)
