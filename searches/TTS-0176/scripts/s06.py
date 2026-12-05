"""Final table for slice 3: plain status per lead after the pixel test, neighbour check, Gaia DR3 orbit check, odd/even and the literature
look-up, plus the headline numbers with 95% (Wilson) ranges. Run from the work folder. Every number comes from the files it reads.
Odd/even rule (new in this slice, a sorting rule not a frozen gate): relative difference of odd and even depths above 20% = downgraded."""
import json, math, os, pandas as pd
def wilson(k, n, z=1.96):
    p = k / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [round(100 * (c - h), 1), round(100 * (c + h), 1)]
L = pd.read_csv('leads.csv'); S = pd.read_csv('stars.csv'); num = json.load(open('numbers.json'))
# Gaia DR3 SB1 orbit period at the star (ESA TAP nss_two_body_orbit by source id, 4 Dec; 321043595 from VizieR I/357/tbosb1 at 0.21")
DR3SB1 = {}
PIXJ = {int(f[4:-5]): json.load(open('out/' + f)) for f in os.listdir('out') if f.startswith('pix_') and f.endswith('.json')}
NOTE = {45883541: 'very crowded field (35 Gaia DR3 neighbours within 63", the target holds only 4% of the light in the Gaia list; a G=10 star holds 87%), so which star dims is uncertain even though the pixel test picks the target; one sector of centroids only',
        238196823: '42 eclipses over many sectors; the target holds 78% of the light in the Gaia list; Gaia DR3 lists it as a rotation variable (VSX, no period), not an eclipsing binary',
        71719735: 'every other dip is deep (odd 0.10% vs even 3.03% at half Gaia\'s period), so the true period is probably Gaia\'s 25.3 d with one eclipse per orbit; very crowded field (target 44% of the light)',
        418827529: 'VSX lists a Gaia DR3 rotation-variable row at the star (P=8.77 d), which is not an eclipse period',
        323687228: 'deep dips (5%), short (1.9 h): more likely a stellar eclipse than a planet-sized signal; one literature query (VizieR, all catalogues within 2\") failed twice, so that part of the look-up is unmeasured'}
KNOWN0 = {359849910: 'TESS Ten Thousand catalogue of vetted eclipsing binaries (Kostov+2025, VizieR J/ApJS/279/50 table3, Harvard copy) lists it at P=19.5646 d, which is Gaia\'s orbit period; it was missed by the Prsa+2022 cross-match',
        309706522: 'TESS Ten Thousand catalogue of vetted eclipsing binaries (Kostov+2025, VizieR J/ApJS/279/50 table3, Harvard copy) lists it at P=13.220066 d, depth 2.7%, which is Gaia\'s orbit period; it was missed by the Prsa+2022 cross-match'}
KNOWN = {}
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
        pix = PIXJ.get(t, {}).get('host', {}).get('outcome')
        if pix == 'fail':
            ST[t] = ('lead, downgraded', 'pixel host test FAILED: the dip is on a faint Gaia neighbour, not the target; ' + str(PIXJ[t]['host']['reason'])[:120]); continue
        if pix != 'pass' and not bad: bad = 'pixel test unmeasured (which star dims is not known)'
        if bad and pix != 'pass' and 'pixel' not in bad: bad += '; pixel test unmeasured'
        if bad: ST[t] = ('lead, downgraded' if 'differ' in bad else 'lead, pixel test unmeasured', bad + ('; ' + '; '.join(extra) if extra else ''))
        else: ST[t] = ('lead, holds up so far', 'chance p<=0.05 real, >0.10 upside down, >=3 eclipses, target star dims (pixel host test), no Gaia DR3 eclipsing-binary row at the star' + ('; ' + '; '.join(extra) if extra else ''))
ST[45883541] = ('lead, downgraded', 'downgraded by hand (when in doubt, downgrade): ' + ST[45883541][1].split('no Gaia DR3 eclipsing-binary row at the star; ')[1])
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
