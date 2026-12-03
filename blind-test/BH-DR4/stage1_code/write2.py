import json
from decisions import D,RANK
k=json.load(open('/mnt/project-files/blind-test/BH-DR4/sealed/answer_key.json'))['stars']
mine={c:("dormant black hole" if v[0]=="black hole" else v[0]) for c,v in D.items()}
short={'dormant black hole':'black hole','neutron star':'neutron star','ordinary binary':'ordinary','bad orbit':'bad orbit'}
def basis(b):
    if b.startswith('DPAC Gaia-BH'): return 'Gaia team BH list, confidence 1'
    if b.startswith('published neutron'): return 'published NS candidate with RV support'
    if b.startswith('refuted'): return 'listed, then ruled out (RVs / luminous / eclipsing)'
    if b.startswith('inferred: good'): return 'inferred: good orbit, mass function under 3'
    if b.startswith('DPAC refute_reason'): return 'Gaia team: spurious orbit'
    if b.startswith('inferred: orbit fails'): return 'inferred: fails quality cuts'
    return b
L=[];A=L.append
A("# Blind test BH-DR4, Stage 2 scoring\n")
A("**Result:** the Stage 1 list found **all 12 of 12 black holes** in the answer key, with **8 false alarms** among its 20 black-hole calls. **Every** false alarm was a low-confidence call except one (BT-07), so the 12 high- and moderate-confidence calls held **11 of 12** true black holes. All 8 neutron stars were found too (1 false alarm). The weak spot was ordinary binaries: 11 of the 30 were called ordinary, and 11 more were called bad orbits. Overall, 40 of 60 codes got the right class (67%, 95% range 54-77%).\n")
A("Scored 3 Dec 2026 (UTC). Stage 1 was not revised.\n")
A("## Checks before scoring\n")
A("- `sealed/answer_key.json` SHA-256 = `fd17d1f8edbfdb091ec9344681aea0b0b1ff79da3a14af9cc6df6bda9f8e4f67`, which matches the line in `HASHES.txt`. The key was created 2026-12-03T01:44Z.")
A("- `STAGE1.md` on main (merged in PR #388 before the key was opened) has SHA-256 `f0ff817593043753cbec9ac7d45ef7920593ac4d333130a5bbc79c804d225f79`, the same as the committed `STAGE1.md.sha256`.")
A("- The key's Gaia source IDs are left out of this file, so the test can be reused.\n")
A("## What the key's classes mean\n")
A("- **Dormant black hole**: on the Gaia team's black-hole list at confidence level 1. These are candidates, not confirmed black holes.")
A("- **Neutron star**: a published neutron-star candidate with radial-velocity support.")
A("- **Ordinary binary**: either on one of those lists but ruled out by radial velocities, a visible companion or eclipses, *or* (\"inferred\") a good orbit whose mass-function lower bound stays under 3 Msun and that is on no list.")
A("- **Bad orbit**: a spurious or poorly determined orbit, either flagged by the Gaia team or (\"inferred\") failing quality cuts.\n")
A("## Confusion table (rows = answer key, columns = Stage 1)\n")
A("| Key \\ Stage 1 | black hole | neutron star | ordinary | bad orbit | total |")
A("|---|---|---|---|---|---|")
cls=["dormant black hole","neutron star","ordinary binary","bad orbit"]
from collections import Counter
M=Counter((k[c]['class'],mine[c]) for c in k)
for t in cls: A(f"| {short[t]} | "+" | ".join(str(M[(t,m)]) for m in cls)+f" | {sum(M[(t,m)] for m in cls)} |")
A("| total | "+" | ".join(str(sum(M[(t,m)] for t in cls)) for m in cls)+" | 60 |\n")
A("## Scores (95% Wilson ranges; every count here is under 200)\n")
A("| Measure | Count | Fraction | 95% range |")
A("|---|---|---|---|")
for row in [("Black holes found (recall)","12/12","100%","76-100%"),("Black-hole calls that were right (precision)","12/20","60%","39-78%"),
 ("Black-hole false alarms","8/20","40%",""),
 ("High-confidence BH calls right","6/7","86%","49-97%"),("Moderate-confidence BH calls right","5/5","100%","57-100%"),("Low-confidence BH calls right","1/8","13%","2-47%"),
 ("High + moderate BH calls right","11/12","92%","65-99%"),
 ("Neutron stars found","8/8","100%","68-100%"),("Neutron-star calls right","8/9","89%","56-98%"),
 ("Ordinary binaries found","11/30","37%","22-54%"),("Ordinary-binary calls right","11/11","100%","74-100%"),
 ("Bad orbits found","9/10","90%","60-98%"),("Bad-orbit calls right","9/20","45%","26-66%"),
 ("All codes, right class","40/60","67%","54-77%")]: A("| "+" | ".join(row)+" |")
A("\n**Ranked list:** the top 5 held 4 black holes, the top 7 held 6, the top 10 held 9 and the top 12 held 11. The 12th true black hole (BT-40) was at rank 15.\n")
A("## The ranked black-hole list against the key\n")
A("| Rank | Code | Stage 1 confidence | Key | Key basis |")
A("|---|---|---|---|---|")
for i,c in enumerate(RANK,1): A(f"| {i} | {c} | {D[c][1]} | {short[k[c]['class']]} | {basis(k[c]['basis'])} |")
A("\n## What went wrong, in plain words\n")
A("1. **BT-07, the one high-confidence false alarm.** It's a red giant in a near-circular 84-day orbit with mass function 9.6. From the Gaia data alone it looked like the cleanest case on the list, but radial velocities or a visible companion rule it out. This is exactly the kind of case that needs spectra before anyone believes it. Gaia's orbit size (or parallax) must be wrong, or the companion is not what the wobble suggests.")
A("2. **Low-confidence black-hole calls were mostly wrong (1 of 8).** Four of them were distant red giants (BT-14, BT-16, BT-26, BT-54) whose mass function is 1.4-2.6. I argued that a normal companion would need an implausibly heavy giant. The key calls them ordinary because the mass function stays under 3 Msun and they are on no list. That is an inferred label, not a measured one, but my argument rested on the giants' brightness with no dust correction, which was the weakest link I flagged. BT-09 and BT-10 were ruled out by radial velocities. BT-41 was a spurious orbit.")
A("3. **Ordinary binaries called bad orbits (11 of 30).** Nine of these are stars the key lists as \"ruled out by RVs / visible companion / eclipses\": BT-01, 08, 22, 27, 28, 31, 37, 51 and 52. For most of them my half-data refits really did disagree. The key's label describes the companion (ordinary), while mine described the Gaia orbit (unreliable), and both can be true at once. Even so, I count each one as a miss, as the key says. The other two (BT-56, BT-59) have periods longer than the data span, which the key treats as good orbits.")
A("4. **One heavy white dwarf partner?** BT-47 (called neutron star, low confidence; dark companion 1.2-1.5 Msun, poor fit) is an ordinary binary in the key. This was the ambiguous white-dwarf/neutron-star mass range I flagged.")
A("5. **BT-40** was a true black hole that I ranked low because the star sits where white dwarfs do. That colour/brightness puzzle is still unexplained here.\n")
A("## Lessons for the toolkit\n")
A("- The physics-only cut works when the orbit is solid and the primary is a dwarf: 11 of 12 high/moderate calls were on the key's black-hole list.")
A("- The red-giant mass argument without dust correction is not reliable: don't promote a giant with mass function under ~3 Msun to a black-hole candidate without extinction and a spectroscopic mass.")
A("- A clean Gaia orbit is still not proof (BT-07). Radial velocities are the decisive test, which matches the project's rule of no public claim before vetting.")
A("- \"Orbit unreliable\" and \"companion ordinary\" are different questions. A future version of this test could score them separately.\n")
A("## Every code\n")
A("| Code | Stage 1 | Confidence | Key | Key basis | Match |")
A("|---|---|---|---|---|---|")
for c in sorted(k): A(f"| {c} | {short[mine[c]]} | {D[c][1]} | {short[k[c]['class']]} | {basis(k[c]['basis'])} | {'yes' if mine[c]==k[c]['class'] else 'no'} |")
A("\nScoring script: `stage1_code/score.py` (reads the sealed key from the project folder).")
open('STAGE2.md','w').write("\n".join(L)+"\n")
