import numpy as np
def elements(A, B, F, G_):
    """Campbell elements from Thiele-Innes constants (mas): a0, inclination (deg), node, omega."""
    u = (A*A+B*B+F*F+G_*G_)/2; v = A*G_-B*F
    a0 = np.sqrt(u+np.sqrt(max(u*u-v*v, 0)))
    om_p = np.arctan2(B-F, A+G_); om_m = np.arctan2(B+F, G_-A)
    omega = (om_p+om_m)/2; Omega = (om_p-om_m)/2
    return float(a0), float(np.degrees(np.arccos(np.clip(v/(a0*a0), -1, 1)))), float(np.degrees(Omega) % 360), float(np.degrees(omega) % 360)
