import json
from decisions import D,RANK
rows=json.load(open('rows2.json'))
L=[]
A=L.append
A("# Blind test BH-DR4, Stage 1 judgements (sealed)\n")
A("**Result:** of the 60 anonymised Gaia DR4 orbits, I judge **20 as black-hole candidates** (7 high, 5 moderate, 8 low confidence), **9 as neutron-star candidates**, **11 as ordinary binaries** and **20 as bad (unreliable) orbits**. These are judgements from the supplied files alone; every \"black hole\" or \"neutron star\" below means *candidate*.\n")
A("Written 3 Dec 2026 (UTC) before the answer key was opened. Stage 2 will score this file as committed, without revising it.\n")
A("## What I used, and what I did not\n")
A("- Inputs: only `/mnt/project-files/blind-test/BH-DR4/input/BT-01..BT-60` (orbit.json, epoch_astrometry.csv, photometry.json) and that folder's README.md. I did not open `sealed/`, any other project folder, the web, any archive or catalogue, the verdicts table, the ledger, or the repository's black-hole search code or notes.")
A("- Disclosure: the session starts with the project's memory index already loaded into my context, without my asking. It mentions, in general terms, that the project ran a Gaia DR4 black-hole search on 2 Dec. It names no BT code, and I did not read any memory file or use that index for any judgement here. Every call below comes from the numbers in the folder.")
A("- Code: written from scratch for this test with numpy/scipy (`stage1_code/` next to this file). The main-sequence mass/brightness table in it is a rough one typed from general knowledge, not looked up.\n")
A("## How I judged, in plain words\n")
A("Gaia watches a star wobble on the sky. The size of the wobble, the time it takes, and the star's distance give the **mass function** `f = a0^3 / P^2` (a0 in AU, P in years), which is a hard floor on the companion's mass in solar masses whenever the wobble is real: the companion weighs at least `f`. Then three questions:\n")
A("1. **Is the orbit real?** I refit every orbit from the per-scan positions myself (5 position/motion/parallax terms plus Thiele-Innes constants, period, eccentricity, periastron), searched all periods from 5 to 6000 days for a better one, compared the orbit against a simple drift-plus-acceleration model, and refit two interleaved halves of the scans **from scratch** to see if each half finds the same orbit. Orbits that fail (another period as good, halves disagree, barely better than a drift, very low significance, period much longer than the ~5-year span) are **bad orbit**.")
A("2. **Could the companion be an ordinary star?** A normal star heavy enough to explain the wobble would usually be bright, and its light would show (and would shrink the wobble). For a main-sequence primary I computed the largest wobble any pair of normal stars (or a star plus a close pair of normal stars) with the observed total brightness could produce; a wobble bigger than that needs a **dark** companion. For a giant primary, a normal companion must be lighter than the giant (heavier stars age first), which needs a giant of at least `4 f` solar masses; I checked whether the star's brightness and colour allow that.")
A("3. **How heavy is the dark companion?** Using the primary's mass from its brightness: dark and above ~3 solar masses is a **black hole** candidate; dark and ~1.3-2.5 is a **neutron star** candidate (white dwarfs top out near 1.4, so 1.2-1.4 is ambiguous and gets low confidence); otherwise **ordinary binary**.\n")
A("**Caveats that apply to everything:** there is no sky position, so I cannot correct for dust; distant red giants may be much brighter and heavier than they look, which is why most giant cases carry low confidence. The per-transit G magnitude is constant within each file, so no brightness variability was usable.\n")
A("**A finding about the input files:** the README says `t_periastron` counts days from JD 2455197.5, but the published elements only fit the scans if it counts from **J2017.5** (JD 2457936.875, i.e. 2739.375 d later). I confirmed this on six orbits (fit chi2 drops e.g. from 1892 to 22 for BT-20) and used J2017.5 throughout. Along-scan positions follow `w = dRA* sin(psi) + dDec cos(psi) + plx * f_AL`.\n")
A("## Ranked black-hole candidate list (most to least confident)\n")
A("| Rank | Code | Confidence | Period (d) | Mass function (Msun) | Dark companion (Msun, rough range) |")
A("|---|---|---|---|---|---|")
for i,c in enumerate(RANK,1):
    x=rows[c]; A(f"| {i} | {c} | {D[c][1]} | {x['P']:.0f} | {x['f'][1]:.1f} | {x['M2'][0]:.1f}-{x['M2'][2]:.1f} |")
A("\nThe companion range uses the 16th-84th percentile of the mass function and a primary mass 15% either side of the estimate (giants: 0.8-3 Msun). It is a guide, not a fit result.\n")
A("## Every code\n")
A("| Code | Judgement | Confidence | Reason (one line) |")
A("|---|---|---|---|")
for c in sorted(D):
    j,cf,why=D[c]; A(f"| {c} | {j} | {cf} | {why} |")
A("\n## Numbers behind each judgement\n")
A("MG = absolute G (no dust correction). Star: MS = main sequence by colour/brightness, giant = brighter than main sequence by over 1.5 mag. a0 = photocentre semi-major axis (mas) from my refit, with its signal-to-noise. f = mass function (median of 4000 draws). dchi2 vs drift = how much better the orbit fits than a 7-term acceleration model; dchi2 vs alt = how much worse the best different period is (both after scaling errors to a good fit). Halves = period found by each half refit from scratch.\n")
A("| Code | G | BP-RP | MG | Star | P pub (d) | P refit (d) | e | a0 (mas) | a0 S/N | plx (mas) | f | dchi2 vs drift | alt P (d) | dchi2 vs alt | halves P (d) | pub signif. |")
A("|"+"---|"*17)
for c in sorted(rows):
    x=rows[c]
    alt=f"{x['altP']:.0f}" if x['altP'] and x['altP']<1e5 else ('drift' if x['altP'] else '-')
    hp=", ".join(f"{p:.0f}" if p<1e5 else "drift" for p in x['halfP'])
    G=x['MG']-5*__import__('math').log10(x['plx']/100)
    A(f"| {c} | {G:.2f} | {x['bprp']:.2f} | {x['MG']:.2f} | {'giant' if x['evol'] else 'MS'} | {x['P_pub']:.1f} | {x['P']:.1f} | {x['e']:.2f} | {x['a0']:.3f} | {x['snr']:.0f} | {x['plx']:.3f} | {x['f'][1]:.2f} | {x['dchi_acc']:.0f} | {alt} | {x['d_alt']:.1f} | {hp} | {x['sig']:.1f} |")
A("\n## Reproduce\n")
A("```\ncd stage1_code\npython3 analyse.py BT-01 ... BT-60   # refit (about 17 s per orbit)\npython3 robust.py BT-01 ... BT-60    # period search + half-data refits (about 23 s per orbit)\npython3 judge.py && python3 judge2.py   # tables; decisions.py holds the hand-written calls\n```\nThe input folder path is set at the top of `fit.py`. SHA-256 of this file is in `STAGE1.md.sha256`.")
open('STAGE1.md','w').write("\n".join(L)+"\n")
