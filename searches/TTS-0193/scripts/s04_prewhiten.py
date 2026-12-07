"""Added after the first pass (s03): the s03 eclipse rule fired on upside-down light curves of the 5 big-wave stars, so it cannot
tell an eclipse from a smooth wave. Here: fit a Fourier series (harmonics 1..6 of 1/P_wave, P_wave = Gaia P/2 and also Gaia P),
subtract it, and look for the deepest narrow dip left in the residual, real vs flipped residual (a bump of the same size is a
control). 'Eclipse left' = residual dip S/N >= 5 and above the residual bump S/N."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, 'scripts')
import s02_search as S, s03_signal as G
def resid(t, f, P, K=6):
    cols = [np.ones_like(t)]
    for k in range(1, K + 1): cols += [np.sin(2*np.pi*k*t/P), np.cos(2*np.pi*k*t/P)]
    X = np.column_stack(cols); c, *_ = np.linalg.lstsq(X, f, rcond=None); return f - X @ c + 1
if __name__ == '__main__':
    s = pd.read_csv('data/sample.csv'); rows = []
    for r in s.itertuples():
        P = float(r.period); row = dict(tic=int(r.tic), P=P)
        try:
            L, _ = S.load(int(r.tic)); t, f = G.clean(L, None)
            if P > 5: row['status'] = 'long period: per-sector quadratic removal erases it; eclipse test not meaningful (unmeasured)'; rows.append(row); continue
            for lab, Pw in (('2P', P), ('P', P)):   # Fourier series on Gaia's P covers both P and P/2 waves
                pass
            rs = resid(t, f, P); sd = np.std(rs)
            row['resid_rms_ppm'] = sd * 1e6
            row['dip_snr'] = G.dip_snr(t, rs, P); row['bump_snr'] = G.dip_snr(t, 2 - rs, P)
            row['eclipse_left'] = bool(row['dip_snr'] >= 5 and row['dip_snr'] > row['bump_snr'])
            row['status'] = 'measured'
        except Exception as e: row['status'] = f'UNMEASURED {type(e).__name__}: {e}'[:200]
        rows.append(row); print(row, flush=True)
    pd.DataFrame(rows).to_csv('data/prewhiten.csv', index=False)
