"""Keplerian helpers: RV = g + Kc*(cos nu + e) - Ks*sin nu  (Kc=K cos w, Ks=K sin w), linear in g,Kc,Ks given P,e,Tp."""
import numpy as np
def kepler_E(M, e):
    E = M + e * np.sin(M)
    for _ in range(60):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E
def nu(t, P, e, Tp):
    M = 2 * np.pi * ((t - Tp) / P % 1.0); E = kepler_E(M, e)
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
def basis(t, P, e, Tp):
    v = nu(t, P, e, Tp); return np.column_stack([np.ones_like(t), np.cos(v) + e, -np.sin(v)])
def fit_lin(t, y, w, P, e, Tp, extra=None):
    X = basis(t, P, e, Tp)
    if extra is not None: X = np.column_stack([X, extra])
    A = X.T @ (w[:, None] * X); b = X.T @ (w * y); beta = np.linalg.solve(A + 1e-12 * np.eye(len(b)), b); fit = X @ beta
    return beta, fit, float((w * (y - fit) ** 2).sum())
