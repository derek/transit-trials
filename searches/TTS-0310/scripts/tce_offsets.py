"""NASA SPOC difference-image offset of the dip from the target (tce_dicco_msky, arcsec; sigma = offset / err) and the odd-even
statistic (tce_bin_oedp_stat) for TCEs at the TOI period (1x). 2-minute targets only: stars without a TCE are unmeasured here."""
import pandas as pd
from transit import known
toi, ctoi, tce = known.lists()
d = pd.read_csv('data/vet20_step1.csv'); out = []
for r in d.itertuples():
    c = tce[(tce.ticid == r.tic) & ((tce.tce_period / r.toi_P - 1).abs() < 0.01)]
    if len(c) == 0: out.append(dict(TOI=r.TOI, tic=r.tic, n_tce=0)); continue
    c = c.sort_values('tce_model_snr', ascending=False).iloc[0]
    out.append(dict(TOI=r.TOI, tic=r.tic, n_tce=1, snr=round(c.tce_model_snr, 1), offset_arcsec=round(c.tce_dicco_msky, 1), offset_err=round(c.tce_dicco_msky_err, 1),
                    offset_sigma=round(c.tce_dicco_msky / c.tce_dicco_msky_err, 1) if c.tce_dicco_msky_err > 0 else None, oddeven_stat=round(c.tce_bin_oedp_stat, 1), tce_depth_ppm=round(c.tce_depth)))
o = pd.DataFrame(out); o.to_csv('data/tce_offsets.csv', index=False); print(o.to_string()); print(tce.attrs.get('fetched_utc'))
