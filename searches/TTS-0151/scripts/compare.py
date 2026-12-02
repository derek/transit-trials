"""Gaia B6: DR4 star sizes vs the sizes our cases use; planet size rescaled at the same dip depth (Rp ~ R*)."""
import pandas as pd, numpy as np, sys
ids = pd.read_csv('/home/user/transit-trials/searches/TTS-0148/data/dr4_ids.csv', dtype=str)
ap = pd.read_csv('dr4_ap_xp.csv', dtype={'source_id': str})
old = pd.read_csv('old.csv')
def col(r, *names):
    for n in names:
        if n in r and pd.notna(r[n]): return float(r[n])
    return np.nan
rows = []
for _, c in ids.iterrows():
    a = ap[ap.source_id == c.dr4_source_id]
    r = a.iloc[0] if len(a) else {}
    o = old[old.number == c.number]
    R_old = float(o.rstar_case.iloc[0]) if len(o) else np.nan
    Rp_old = float(o.rp_case_re.iloc[0]) if len(o) and pd.notna(o.rp_case_re.iloc[0]) else np.nan
    rf, rflo, rfhi = col(r, 'radius_flame'), col(r, 'radius_flame_lower'), col(r, 'radius_flame_upper')
    rg, rglo, rghi = col(r, 'radius_gspphot'), col(r, 'radius_gspphot_lower'), col(r, 'radius_gspphot_upper')
    R4, lo, hi, which = (rf, rflo, rfhi, 'FLAME') if np.isfinite(rf) else ((rg, rglo, rghi, 'GSP-Phot') if np.isfinite(rg) else (np.nan,)*3 + ('none',))
    ratio = R4 / R_old if np.isfinite(R4) and np.isfinite(R_old) else np.nan
    inside = (lo <= R_old <= hi) if np.isfinite(lo) and np.isfinite(hi) and np.isfinite(R_old) else None
    rows.append(dict(number=c.number, code_name=c.code_name, star=c.id, verdict=c.verdict, dr4_source_id=c.dr4_source_id,
        in_ap=len(a) > 0, rstar_case=R_old, rstar_dr4=R4, rstar_dr4_lo=lo, rstar_dr4_hi=hi, dr4_method=which,
        mass_flame=col(r, 'mass_flame'), teff_gspphot=col(r, 'teff_gspphot'), ratio=ratio,
        case_value_inside_dr4_range=inside, rp_case_re=Rp_old, rp_dr4_re=Rp_old * ratio if np.isfinite(Rp_old) else np.nan))
T = pd.DataFrame(rows); T.to_csv('b6_compare.csv', index=False)
pd.set_option('display.width', 250)
print(T[['number','code_name','in_ap','dr4_method','rstar_case','rstar_dr4','rstar_dr4_lo','rstar_dr4_hi','ratio','case_value_inside_dr4_range','rp_case_re','rp_dr4_re']].round(3).to_string())
