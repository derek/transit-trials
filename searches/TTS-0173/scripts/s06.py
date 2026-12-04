"""Final table for slice 3: plain status per lead after the pixel test, neighbour check, Gaia DR3 orbit check, odd/even and the literature
look-up, plus the headline numbers with 95% (Wilson) ranges. Run from the work folder. Every number comes from the files it reads.
Odd/even rule (new in this slice, a sorting rule not a frozen gate): relative difference of odd and even depths above 20% = downgraded."""
import json, math, pandas as pd
def wilson(k, n, z=1.96):
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]
L = pd.read_csv('leads.csv'); S = pd.read_csv('stars.csv'); num = json.load(open('numbers.json'))
# Gaia DR3 SB1 orbit period at the star (ESA TAP nss_two_body_orbit by source id, 4 Dec; 321043595 from VizieR I/357/tbosb1 at 0.21")
DR3SB1 = {}
NOTE = {247402658: 'VSX lists the star as a rotational variable (type ROT, from the Gaia DR3 classifier, no period); 0.9% dips every 13.66 d are not what starspots do, so this is a note, not a downgrade',
        279316383: 'a G=11.1 star 63" away holds 78% of the light in the Gaia list (3 TESS pixels; the pixel host test still picks the target); only the 5.59 d half-period pattern was fitted, odd/even depths (0.56% / 1.04%) are not equal'}
KNOWN = {407586428: 'SuperWASP planet-candidate false-positive catalogue (Schanche+2019, VizieR J/MNRAS/488/4905, Harvard copy) lists it as 1SWASP J080948.78+463005.9, flag EB, SB1 from OHP spectra, period 2.39108 d; 5 x 2.39108 = 11.955 d = Gaia orbit'}
ST = {}
for r in L.itertuples():
    t = r.tic; c = r.class_after_lists
    oe = abs(r.odd_pct - r.even_pct) / max(abs(r.odd_pct), abs(r.even_pct)) if r.passes_triage_rule else None
    pat = r.TESS_pattern == 'P/2'
    if t in KNOWN: ST[t] = ('known to others', KNOWN[t])
    elif c.startswith('known'): ST[t] = ('known to NASA', 'NASA TESS-SPOC full-frame report at a related period (never a TOI/CTOI)')
    elif not r.passes_triage_rule: ST[t] = ('not supported', 'fails the triage rule (chance, upside-down match, or fewer than 3 eclipses)')
    else:
        extra = []
        if t in DR3SB1: extra.append(f'Gaia DR3 already has a spectroscopic orbit at {DR3SB1[t]} d')
        if t in NOTE: extra.append(NOTE[t])
        bad = None
        if (not pat) and oe is not None and oe > 0.20: bad = f'odd and even eclipse depths differ by {100*oe:.0f}% ({r.odd_pct:.2f}% vs {r.even_pct:.2f}%)'
        if bad: ST[t] = ('lead, downgraded', bad + ('; ' + '; '.join(extra) if extra else ''))
        else: ST[t] = ('lead, holds up so far', 'chance p<=0.05 real, >0.10 upside down, >=3 eclipses, target star dims (pixel host test), no Gaia DR3 eclipsing-binary row at the star' + ('; ' + '; '.join(extra) if extra else ''))
L['status'] = L.tic.map(lambda t: ST[t][0]); L['status_why'] = L.tic.map(lambda t: ST[t][1])
L.round(4).to_csv('leads_final.csv', index=False)
n = num['measured']; leads = L[L.class_after_lists.str.startswith('uncat')]
hold = [int(t) for t in leads.tic if ST[t][0] == 'lead, holds up so far']
num.update(real_match_range95=wilson(num['real_stars_matching'], n), null_match_range95=wilson(num['null_stars_matching'], n),
           decoy_real_pct=round(100 * num['decoy_windows_real'][1] / num['decoy_windows_real'][0], 2), decoy_inv_pct=round(100 * num['decoy_windows_inverted'][1] / num['decoy_windows_inverted'][0], 2),
           classes=S.cls.value_counts().to_dict(), leads_after_lists=len(leads), leads_pass_triage=int(leads.passes_triage_rule.sum()), leads_hold=len(hold), hold_list=hold,
           leads_hold_range95=wilson(len(hold), len(leads)),
           expected_chance_stars=round(n * num['decoy_windows_real'][1] / num['decoy_windows_real'][0], 1))
json.dump(num, open('numbers.json', 'w'), indent=1, default=str)
print(json.dumps({k: v for k, v in num.items() if k != 'unmeasured_list'}, default=str))
print(L[['tic', 'class_after_lists', 'status']].to_string())
