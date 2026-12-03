# Blind test BH-DR4, Stage 2 scoring

**Result:** the Stage 1 list found **all 12 of 12 black holes** in the answer key, with **8 false alarms** among its 20 black-hole calls. **Every** false alarm was a low-confidence call except one (BT-07), so the 12 high- and moderate-confidence calls held **11 of 12** true black holes. All 8 neutron stars were found too (1 false alarm). The weak spot was ordinary binaries: 11 of the 30 were called ordinary, and 11 more were called bad orbits. Overall, 40 of 60 codes got the right class (67%, 95% range 54-77%).

Scored 3 Dec 2026 (UTC). Stage 1 was not revised.

## Checks before scoring

- `sealed/answer_key.json` SHA-256 = `fd17d1f8edbfdb091ec9344681aea0b0b1ff79da3a14af9cc6df6bda9f8e4f67`, which matches the line in `HASHES.txt`. The key was created 2026-12-03T01:44Z.
- `STAGE1.md` on main (merged in PR #388 before the key was opened) has SHA-256 `f0ff817593043753cbec9ac7d45ef7920593ac4d333130a5bbc79c804d225f79`, the same as the committed `STAGE1.md.sha256`.
- The key's Gaia source IDs are left out of this file, so the test can be reused.

## What the key's classes mean

- **Dormant black hole**: on the Gaia team's black-hole list at confidence level 1. These are candidates, not confirmed black holes.
- **Neutron star**: a published neutron-star candidate with radial-velocity support.
- **Ordinary binary**: either on one of those lists but ruled out by radial velocities, a visible companion or eclipses, *or* ("inferred") a good orbit whose mass-function lower bound stays under 3 Msun and that is on no list.
- **Bad orbit**: a spurious or poorly determined orbit, either flagged by the Gaia team or ("inferred") failing quality cuts.

## Confusion table (rows = answer key, columns = Stage 1)

| Key \ Stage 1 | black hole | neutron star | ordinary | bad orbit | total |
|---|---|---|---|---|---|
| black hole | 12 | 0 | 0 | 0 | 12 |
| neutron star | 0 | 8 | 0 | 0 | 8 |
| ordinary | 7 | 1 | 11 | 11 | 30 |
| bad orbit | 1 | 0 | 0 | 9 | 10 |
| total | 20 | 9 | 11 | 20 | 60 |

## Scores (95% Wilson ranges; every count here is under 200)

| Measure | Count | Fraction | 95% range |
|---|---|---|---|
| Black holes found (recall) | 12/12 | 100% | 76-100% |
| Black-hole calls that were right (precision) | 12/20 | 60% | 39-78% |
| Black-hole false alarms | 8/20 | 40% |  |
| High-confidence BH calls right | 6/7 | 86% | 49-97% |
| Moderate-confidence BH calls right | 5/5 | 100% | 57-100% |
| Low-confidence BH calls right | 1/8 | 13% | 2-47% |
| High + moderate BH calls right | 11/12 | 92% | 65-99% |
| Neutron stars found | 8/8 | 100% | 68-100% |
| Neutron-star calls right | 8/9 | 89% | 56-98% |
| Ordinary binaries found | 11/30 | 37% | 22-54% |
| Ordinary-binary calls right | 11/11 | 100% | 74-100% |
| Bad orbits found | 9/10 | 90% | 60-98% |
| Bad-orbit calls right | 9/20 | 45% | 26-66% |
| All codes, right class | 40/60 | 67% | 54-77% |

**Ranked list:** the top 5 held 4 black holes, the top 7 held 6, the top 10 held 9 and the top 12 held 11. The 12th true black hole (BT-40) was at rank 15.

## The ranked black-hole list against the key

| Rank | Code | Stage 1 confidence | Key | Key basis |
|---|---|---|---|---|
| 1 | BT-43 | high | black hole | Gaia team BH list, confidence 1 |
| 2 | BT-13 | high | black hole | Gaia team BH list, confidence 1 |
| 3 | BT-07 | high | ordinary | listed, then ruled out (RVs / luminous / eclipsing) |
| 4 | BT-46 | high | black hole | Gaia team BH list, confidence 1 |
| 5 | BT-36 | high | black hole | Gaia team BH list, confidence 1 |
| 6 | BT-42 | high | black hole | Gaia team BH list, confidence 1 |
| 7 | BT-55 | high | black hole | Gaia team BH list, confidence 1 |
| 8 | BT-32 | moderate | black hole | Gaia team BH list, confidence 1 |
| 9 | BT-11 | moderate | black hole | Gaia team BH list, confidence 1 |
| 10 | BT-04 | moderate | black hole | Gaia team BH list, confidence 1 |
| 11 | BT-45 | moderate | black hole | Gaia team BH list, confidence 1 |
| 12 | BT-49 | moderate | black hole | Gaia team BH list, confidence 1 |
| 13 | BT-09 | low | ordinary | listed, then ruled out (RVs / luminous / eclipsing) |
| 14 | BT-10 | low | ordinary | listed, then ruled out (RVs / luminous / eclipsing) |
| 15 | BT-40 | low | black hole | Gaia team BH list, confidence 1 |
| 16 | BT-41 | low | bad orbit | Gaia team: spurious orbit |
| 17 | BT-26 | low | ordinary | inferred: good orbit, mass function under 3 |
| 18 | BT-14 | low | ordinary | inferred: good orbit, mass function under 3 |
| 19 | BT-16 | low | ordinary | inferred: good orbit, mass function under 3 |
| 20 | BT-54 | low | ordinary | inferred: good orbit, mass function under 3 |

## What went wrong, in plain words

1. **BT-07, the one high-confidence false alarm.** It's a red giant in a near-circular 84-day orbit with mass function 9.6. From the Gaia data alone it looked like the cleanest case on the list, but radial velocities or a visible companion rule it out. This is exactly the kind of case that needs spectra before anyone believes it. Gaia's orbit size (or parallax) must be wrong, or the companion is not what the wobble suggests.
2. **Low-confidence black-hole calls were mostly wrong (1 of 8).** Four of them were distant red giants (BT-14, BT-16, BT-26, BT-54) whose mass function is 1.4-2.6. I argued that a normal companion would need an implausibly heavy giant. The key calls them ordinary because the mass function stays under 3 Msun and they are on no list. That is an inferred label, not a measured one, but my argument rested on the giants' brightness with no dust correction, which was the weakest link I flagged. BT-09 and BT-10 were ruled out by radial velocities. BT-41 was a spurious orbit.
3. **Ordinary binaries called bad orbits (11 of 30).** Nine of these are stars the key lists as "ruled out by RVs / visible companion / eclipses": BT-01, 08, 22, 27, 28, 31, 37, 51 and 52. For most of them my half-data refits really did disagree. The key's label describes the companion (ordinary), while mine described the Gaia orbit (unreliable), and both can be true at once. Even so, I count each one as a miss, as the key says. The other two (BT-56, BT-59) have periods longer than the data span, which the key treats as good orbits.
4. **One heavy white dwarf partner?** BT-47 (called neutron star, low confidence; dark companion 1.2-1.5 Msun, poor fit) is an ordinary binary in the key. This was the ambiguous white-dwarf/neutron-star mass range I flagged.
5. **BT-40** was a true black hole that I ranked low because the star sits where white dwarfs do. That colour/brightness puzzle is still unexplained here.

## Lessons for the toolkit

- The physics-only cut works when the orbit is solid and the primary is a dwarf: 11 of 12 high/moderate calls were on the key's black-hole list.
- The red-giant mass argument without dust correction is not reliable: don't promote a giant with mass function under ~3 Msun to a black-hole candidate without extinction and a spectroscopic mass.
- A clean Gaia orbit is still not proof (BT-07). Radial velocities are the decisive test, which matches the project's rule of no public claim before vetting.
- "Orbit unreliable" and "companion ordinary" are different questions. A future version of this test could score them separately.

## Every code

| Code | Stage 1 | Confidence | Key | Key basis | Match |
|---|---|---|---|---|---|
| BT-01 | bad orbit | moderate | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-02 | ordinary | low | ordinary | inferred: good orbit, mass function under 3 | yes |
| BT-03 | neutron star | moderate | neutron star | published NS candidate with RV support | yes |
| BT-04 | black hole | moderate | black hole | Gaia team BH list, confidence 1 | yes |
| BT-05 | ordinary | moderate | ordinary | inferred: good orbit, mass function under 3 | yes |
| BT-06 | ordinary | moderate | ordinary | inferred: good orbit, mass function under 3 | yes |
| BT-07 | black hole | high | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-08 | bad orbit | high | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-09 | black hole | low | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-10 | black hole | low | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-11 | black hole | moderate | black hole | Gaia team BH list, confidence 1 | yes |
| BT-12 | ordinary | low | ordinary | inferred: good orbit, mass function under 3 | yes |
| BT-13 | black hole | high | black hole | Gaia team BH list, confidence 1 | yes |
| BT-14 | black hole | low | ordinary | inferred: good orbit, mass function under 3 | no |
| BT-15 | neutron star | moderate | neutron star | published NS candidate with RV support | yes |
| BT-16 | black hole | low | ordinary | inferred: good orbit, mass function under 3 | no |
| BT-17 | neutron star | low | neutron star | published NS candidate with RV support | yes |
| BT-18 | neutron star | moderate | neutron star | published NS candidate with RV support | yes |
| BT-19 | bad orbit | high | bad orbit | Gaia team: spurious orbit | yes |
| BT-20 | neutron star | moderate | neutron star | published NS candidate with RV support | yes |
| BT-21 | bad orbit | high | bad orbit | Gaia team: spurious orbit | yes |
| BT-22 | bad orbit | high | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-23 | bad orbit | moderate | bad orbit | Gaia team: spurious orbit | yes |
| BT-24 | bad orbit | high | bad orbit | Gaia team: spurious orbit | yes |
| BT-25 | ordinary | low | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | yes |
| BT-26 | black hole | low | ordinary | inferred: good orbit, mass function under 3 | no |
| BT-27 | bad orbit | high | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-28 | bad orbit | high | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-29 | ordinary | low | ordinary | inferred: good orbit, mass function under 3 | yes |
| BT-30 | bad orbit | high | bad orbit | inferred: fails quality cuts | yes |
| BT-31 | bad orbit | high | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-32 | black hole | moderate | black hole | Gaia team BH list, confidence 1 | yes |
| BT-33 | neutron star | moderate | neutron star | published NS candidate with RV support | yes |
| BT-34 | bad orbit | low | bad orbit | Gaia team: spurious orbit | yes |
| BT-35 | bad orbit | high | bad orbit | Gaia team: spurious orbit | yes |
| BT-36 | black hole | high | black hole | Gaia team BH list, confidence 1 | yes |
| BT-37 | bad orbit | moderate | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-38 | ordinary | low | ordinary | inferred: good orbit, mass function under 3 | yes |
| BT-39 | neutron star | moderate | neutron star | published NS candidate with RV support | yes |
| BT-40 | black hole | low | black hole | Gaia team BH list, confidence 1 | yes |
| BT-41 | black hole | low | bad orbit | Gaia team: spurious orbit | no |
| BT-42 | black hole | high | black hole | Gaia team BH list, confidence 1 | yes |
| BT-43 | black hole | high | black hole | Gaia team BH list, confidence 1 | yes |
| BT-44 | ordinary | low | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | yes |
| BT-45 | black hole | moderate | black hole | Gaia team BH list, confidence 1 | yes |
| BT-46 | black hole | high | black hole | Gaia team BH list, confidence 1 | yes |
| BT-47 | neutron star | low | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-48 | bad orbit | high | bad orbit | inferred: fails quality cuts | yes |
| BT-49 | black hole | moderate | black hole | Gaia team BH list, confidence 1 | yes |
| BT-50 | ordinary | low | ordinary | inferred: good orbit, mass function under 3 | yes |
| BT-51 | bad orbit | high | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-52 | bad orbit | moderate | ordinary | listed, then ruled out (RVs / luminous / eclipsing) | no |
| BT-53 | neutron star | high | neutron star | published NS candidate with RV support | yes |
| BT-54 | black hole | low | ordinary | inferred: good orbit, mass function under 3 | no |
| BT-55 | black hole | high | black hole | Gaia team BH list, confidence 1 | yes |
| BT-56 | bad orbit | low | ordinary | inferred: good orbit, mass function under 3 | no |
| BT-57 | bad orbit | moderate | bad orbit | Gaia team: spurious orbit | yes |
| BT-58 | ordinary | low | ordinary | inferred: good orbit, mass function under 3 | yes |
| BT-59 | bad orbit | moderate | ordinary | inferred: good orbit, mass function under 3 | no |
| BT-60 | ordinary | low | ordinary | inferred: good orbit, mass function under 3 | yes |

Scoring script: `stage1_code/score.py` (reads the sealed key from the project folder).
