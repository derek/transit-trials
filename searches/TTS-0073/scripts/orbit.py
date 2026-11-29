"""Gaia DR3 two-body orbit -> the light-travel-time (LTTE) curve it predicts for an eclipsing pair.

If the eclipsing pair is the star Gaia sees wobbling (hypothesis A: the bright Gaia star is itself the pair),
its eclipses arrive late when it is on the far side of its orbit and early on the near side:
    delay(t) = z1(t) / c,  z1 = a1 sin i (X sin w + Y cos w),  X = cos E - e,  Y = sqrt(1-e^2) sin E
(w = the visible star's argument of periastron; z positive = away from us). Gaia's Thiele-Innes C, H are
exactly a1 sin i sin w and a1 sin i cos w for AstroSpectroSB1; for SB1 we use K1 and w; for an astrometric-only
('Orbital') solution w is known only up to 180 degrees, so the sign of the curve is free, and the photocentre
orbit a0 is a lower limit on a1 (a third star's light shrinks the wobble).
If instead the eclipsing pair is Gaia's faint companion (hypothesis B), its delay is -z1 * M1/M2 (opposite sign).
An eclipsing star in the pixels that is not part of this orbit (hypothesis C) shows no such curve.
Times: Gaia t_periastron is days from 2016.0 = BJD 2457389.0 = BTJD 389.0 (PROCESS_GUIDE step 8).
"""
import numpy as np

AU_LIGHT_S = 499.004784
BTJD_2016 = 389.0


def kepler_E(M, e):
    E = M + e * np.sin(M) if e < 0.8 else np.pi * np.ones_like(M)
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E


def XY(t_btjd, P, tp_btjd, e):
    M = 2 * np.pi * (np.asarray(t_btjd, float) - tp_btjd) / P
    E = kepler_E(np.mod(M, 2 * np.pi), e)
    return np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)


def thiele_innes(A, B, F, G):
    """photocentre semi-major axis a0 (same unit as A..G), inclination (deg), w (deg, up to 180), Omega (deg)."""
    u = (A * A + B * B + F * F + G * G) / 2
    v = A * G - B * F
    a0 = np.sqrt(u + np.sqrt(max(u * u - v * v, 0)))
    wpO = np.arctan2(B - F, A + G); wmO = np.arctan2(-B - F, A - G)
    w = (wpO + wmO) / 2; Om = (wpO - wmO) / 2
    # inclination from the two invariants
    ci = v / (a0 * a0) if a0 > 0 else np.nan
    i = np.degrees(np.arccos(np.clip(ci, -1, 1)))
    return a0, i, np.degrees(w) % 360, np.degrees(Om) % 360


def prediction(o):
    """dict for one Gaia nss_two_body_orbit row (pandas Series): period, tp (BTJD), e, w (deg), a1 sin i (AU),
    sign_known (bool), what (text). a1 sin i is the hypothesis-A amplitude (lower limit for astrometric orbits)."""
    P = float(o['period']); e = float(o['eccentricity']) if np.isfinite(o['eccentricity']) else 0.0
    tp = BTJD_2016 + float(o['t_periastron']); plx = float(o['parallax'])
    typ = o['nss_solution_type']
    out = dict(P=P, tp=tp, e=e, type=typ)
    if typ == 'SB1':
        K = float(o['semi_amplitude_primary'])                      # km/s
        a1sini_km = K * P * 86400 * np.sqrt(1 - e * e) / (2 * np.pi)
        out.update(w=float(o['arg_periastron']), a1sini_AU=a1sini_km / 1.495978707e8, sign_known=True,
                   what='spectroscopic (K1, w): sign and size known for hypothesis A')
    elif typ == 'AstroSpectroSB1':
        C, H = float(o['c_thiele_innes']), float(o['h_thiele_innes'])
        A, B, F, G = (float(o[k + '_thiele_innes']) for k in 'abfg')
        a0, inc, w_ti, Om = thiele_innes(A, B, F, G)
        # C, H: Gaia gives them in AU for AstroSpectroSB1 (check: sqrt(C^2+H^2) must match a0 sin i / parallax)
        a1sini = np.hypot(C, H)
        out.update(w=float(np.degrees(np.arctan2(C, H)) % 360), a1sini_AU=a1sini, sign_known=True,
                   a0_mas=a0, inc=inc, a0sini_AU=a0 * np.sin(np.radians(inc)) / plx,
                   what='astrometric + spectroscopic (C, H): sign and size known for hypothesis A')
    else:   # Orbital (astrometric only)
        A, B, F, G = (float(o[k + '_thiele_innes']) for k in 'abfg')
        a0, inc, w, Om = thiele_innes(A, B, F, G)
        out.update(w=w, a1sini_AU=a0 * np.sin(np.radians(inc)) / plx, sign_known=False, a0_mas=a0, inc=inc,
                   what='astrometric only: w known up to 180 deg (sign free); photocentre size is a lower limit on a1')
    out['A_s'] = out['a1sini_AU'] * AU_LIGHT_S
    return out


def delay(t_btjd, pr):
    """hypothesis-A delay in seconds (positive = late)."""
    X, Y = XY(t_btjd, pr['P'], pr['tp'], pr['e'])
    w = np.radians(pr['w'])
    return pr['A_s'] * (X * np.sin(w) + Y * np.cos(w))
