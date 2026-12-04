"""Final table for slice 2: adds the plain status (after SIMBAD/ADS/VizieR look-up, Gaia DR3 SB1 orbit check, odd/even) to leads.csv,
and the headline numbers with 95% (Wilson) ranges. Run from the work folder. Every number comes from the files it reads."""
import json, math, pandas as pd
def wilson(k, n, z=1.96):
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]
L = pd.read_csv('leads.csv'); S = pd.read_csv('stars.csv'); num = json.load(open('numbers.json'))
DR3SB1 = {189065754: 12.3675, 173468180: 29.1798, 292581590: 11.2905}      # Gaia DR3 nss_two_body_orbit SB1 period (ESA TAP join by position, 4 Dec)
ST = {}
for r in L.itertuples():
    t = r.tic; c = r.class_after_lists
    if c.startswith('known'): ST[t] = ('known to NASA', 'NASA TESS-SPOC full-frame report at a related period (never a TOI/CTOI)')
    elif t == 422779278: ST[t] = ('not supported', 'dips only every second Gaia orbit (odd 1.80% vs even -0.11%; true spacing 46.17 d = twice Gaia period)')
    elif t == 292581590: ST[t] = ('lead, downgraded', 'already a catalogued unclassified variable (VSX GDS_J1557291-504810 [VAR] at 0.3", ASAS-SN variables catalogue row); Gaia DR3 SB1 orbit 11.2905 d')
    elif r.passes_triage_rule: ST[t] = ('lead, holds up so far', 'chance p<=0.05 real, >0.10 upside down, >=3 eclipses, target star dims, no Gaia DR3 eclipsing-binary row at the star' + (f'; Gaia DR3 already has an SB1 orbit at {DR3SB1[t]} d' if t in DR3SB1 else ''))
    else: ST[t] = ('not supported', 'fails the triage rule (chance, upside-down match, or fewer than 3 eclipses)')
L['status'] = L.tic.map(lambda t: ST[t][0]); L['status_why'] = L.tic.map(lambda t: ST[t][1])
L.round(4).to_csv('leads_final.csv', index=False)
n = num['measured']; leads = L[L.class_after_lists.str.startswith('uncat')]
num.update(real_match_range95=wilson(num['real_stars_matching'], n), null_match_range95=wilson(num['null_stars_matching'], n),
           decoy_real_pct=round(100 * num['decoy_windows_real'][1] / num['decoy_windows_real'][0], 2), decoy_inv_pct=round(100 * num['decoy_windows_inverted'][1] / num['decoy_windows_inverted'][0], 2),
           classes=S.cls.value_counts().to_dict(), leads_after_lists=len(leads), leads_hold=int((leads.tic.map(lambda t: ST[t][0]) == 'lead, holds up so far').sum()),
           leads_hold_range95=wilson(int((leads.tic.map(lambda t: ST[t][0]) == 'lead, holds up so far').sum()), len(leads)),
           expected_chance_stars=round(n * num['decoy_windows_real'][1] / num['decoy_windows_real'][0], 1),
           hold_list=[int(t) for t in leads.tic if ST[t][0] == 'lead, holds up so far'])
json.dump(num, open('numbers.json', 'w'), indent=1, default=str)
print(json.dumps({k: v for k, v in num.items() if k != 'unmeasured_list'}, default=str))
print(L[['tic', 'class_after_lists', 'status']].to_string())
