# TTS-0170: Do Gaia DR4's short "wobble" orbits hide eclipsing star pairs? (slice 3)

**Result: 28 of 109 measured stars dip in TESS at exactly Gaia's orbit period (upside-down check: 5 of 109; chance
alone: about 4). 10 of the 28 are already known to someone, 18 are in none of the lists we checked, and 3 of those 18
hold up through the first round of checks. They are leads for eclipsing pairs, not candidates.** "In none of the lists we
checked" never means new. 51 of the 160 stars have no TESS light curve (unmeasured, not clear). TRICERATOPS and
ground-survey light curves were not run (unmeasured). No planet candidate was involved and no case was opened. This is
Gaia focus line B24b, the third slice of TTS-0152 (slices 1 and 2: TTS-0152/TTS-0165, TTS-0169).

## The idea in plain words
Gaia DR4 (released 2 December 2026) lists stars it saw wobble on the sky because an unseen partner pulls on them. When
the orbit is seen almost exactly edge-on and the two stars are close (orbits of 10-30 days), the stars may pass in front
of each other, so the star dims once or twice every orbit. A pair that both wobbles and eclipses is valuable: the wobble
gives the size and tilt of the orbit, the eclipses give the sizes of the stars, and together they give the stars' true
masses. This slice looks at the next 160 stars on the list (Gaia G 11.54-12.11).

## Sample (data/sample.csv)
The same list as slices 1 and 2 (`TTS-0152/data/not_yet_searched.csv`, then `TTS-0169/data/not_yet_searched.csv`): Gaia DR4
`nss_two_body_orbit` astrometric orbits of 0.5-30 days, inclination 88-92 degrees, minus stars Gaia itself lists as
eclipsing. **Slice 3 = the next 160 brightest.** Each was matched to the TESS Input Catalog by position (DR4 position
moved back to 2000 with Gaia's proper motion; 160 of 160 matched within 0.008"; MAST, 4 Dec 2026). 843 stars are left in
`data/not_yet_searched.csv`.

## Method (scripts/; DIPLO 0.5.0, frozen `periodic_gates_v8`, nothing changed)
Identical to slice 2 (see TTS-0169/README.md): the toolkit's periodic search on each star's TESS light curve (SPOC 2-minute
and TESS-SPOC full-frame), right way up and upside down with the same settings, periods 4.5-35 d, masking peaks above the
frozen search cutoffs (semi 12.0, coherent 14.86). A peak "matches" if it sits at Gaia's period, or half of it, within 1%
or 3 Gaia errors; the chance rate comes from 20 made-up decoy periods per star. Then, on the matching stars: the TESS
eclipsing-binary catalogue, VSX, the TOI/CTOI/SPOC TCE lists (period ratios n/m up to 10) and NASA's TESS-SPOC full-frame
reports (fetched 4 Dec 2026 19:56 UTC). On the 18 that the lists did not name: the chance test at Gaia's period (150 decoy
periods) and eclipse counting (`s03`), the TTS-0165 triage rule (real-sky chance p of 0.05 or less, upside-down p above
0.10, at least 3 eclipses at 3 sigma), the pixel test on the 7 that passed it (DIPLO `transit.pixels.run`), Gaia DR3
neighbours within 63", the Gaia DR3 eclipsing-binary list within 120", Gaia DR3 spectroscopic-orbit rows at the star, and a
SIMBAD / ADS / VizieR / VSX look-up (`tools/literature.py`, results in `literature/`).
**New in this slice** (the slice 2 suggestion, applied to the sorting only): a lead whose odd and even eclipse depths differ
by more than 20% is marked downgraded. It is a helper sorting rule, not a DIPLO gate, and the 20% limit was chosen by us
(not from a calibration run), so it is a hunch. It is not applied to stars that match at half of Gaia's period, where odd
and even eclipses can be primary against secondary or the odd ones simply absent (one eclipse per orbit).

## What we found (`data/stars.csv`, `data/leads.csv`, `numbers.json`)
| Class | Stars |
| --- | --- |
| Dips at Gaia's period, already a catalogued eclipsing binary (TESS EB catalogue 4, VSX 2) | 6 |
| Dips at Gaia's period, already in NASA's lists (TOI/CTOI/SPOC TCE 2, TESS-SPOC full-frame report only 2) | 4 |
| Dips at Gaia's period, in none of the lists checked (leads) | 18 |
| No dips at Gaia's period | 81 |
| No TESS light curve (unmeasured) | 51 |

Real stars matching: 28 of 109 (26%, 95% range 18-35%); upside down: 5 of 109 (4.6%, 2.0-10.3%). The decoy periods matched
in 79 of 2,180 windows on real light curves (3.6%) and 13 of 2,180 upside down (0.6%), so about 4 real stars would match by
chance. Slice 1 gave 40 of 142 (28%), slice 2 gave 27 of 139 (19%). Upside-down matches (5) run above the decoy rate there
(about 0.7 expected) in this slice and in slice 2; we have not worked out why.

**The 7 leads that passed the sorting rule** (all: target star is the best host in the pixel test, no Gaia DR3 eclipsing-binary
row within 120" of the star except TIC 114300563 which failed the rule anyway):

| TIC | Gaia orbit (d) | TESS pattern | Eclipses (3 sigma+) | Depth | Length (h) | Odd / even depth | Gaia G | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 321043595 | 11.095 | eclipses at Gaia's period (and an alike dip at half of it) | 9 | 0.34% | 1.9 | one eclipse per orbit | 11.9 | Lead, holds up so far. Gaia DR3 already has a spectroscopic orbit at 11.092 d |
| 142932503 | 18.678 | Gaia's period | 10 | 0.35% | 3.6 | 0.37% / 0.34% | 11.7 | Lead, holds up so far. Gaia DR3 already has a spectroscopic orbit at 18.688 d |
| 65803834 | 15.438 | Gaia's period | 4 | 0.90% | 1.0 | 0.83% / 0.97% | 11.9 | Lead, holds up so far. Listed by others as a wide-binary / young-association candidate, no eclipsing entry |
| 124334373 | 10.033 | Gaia's period | 6 | 0.56% | 1.9 | 0.66% / 0.50% | 11.6 | **Downgraded:** odd and even depths differ by 25% |
| 140710110 | 28.839 | Gaia's period | 3 | 0.42% | 3.6 | 0.60% / 0.37% | 11.6 | **Downgraded:** odd and even differ by 39%; Gaia DR3 orbit 28.825 d |
| 95247597 | 14.376 | Gaia's period | 4 | 0.79% | 3.6 | 0.89% / 0.68% | 12.1 | **Downgraded:** odd and even differ by 24%; in the TESS Ten Thousand paper's unvetted list; a Gaia DR3 orbit row exists (period not read) |
| 22705959 | 11.377 | eclipses at Gaia's period (every second dip at half of it) | 7 | 0.24% | 6.0 | one eclipse per orbit | 11.6 | **Downgraded:** a candidate variable in the ATLAS catalogue; a G = 13.4 star 40" away holds 14% of the light; Gaia DR3 orbit 11.378 d |

TIC 124334373 is in the TESS Ten Thousand paper's list of about 900,000 *unvetted* targets (Kostov+2025, VizieR table 2), not
its vetted list, so that is not a classification. Four of the 7 (321043595, 142932503, 140710110, 22705959) already had a
Gaia DR3 spectroscopic orbit at the same period, so they are likely known binaries whose eclipses nobody listed. The 11 not
supported fail the sorting rule on chance (p above 0.05), an upside-down match, or having fewer than 3 eclipses at 3 sigma.
The odd/even percentages come from a fit at the best fixed period with 3-10 eclipses and no error bars; the 20% limit is
therefore only a rough sort.

## Earlier leads (TTS-0169)
Not re-tested here. The pixel-test centroid shifts in TTS-0169's README for TIC 81150287 and 189065754 are small compared with a
pixel (0.06-0.35 pixel, `pix_*.json` `shifts_pix`) and the host fit prefers the target by a very large margin, so we leave
them as "still to settle" until ground-survey light curves can show which star dims. TRICERATOPS on TIC 78235958, 32094209 and
81150287 (about 70 minutes each, alone) was **not run** (unmeasured): the time box could not hold it. It stays queued.

## Not checked (so none of this is a result)
TRICERATOPS (about 70 minutes per star: **unmeasured** for the 3 leads that hold up), ASAS-SN, ZTF, KELT and WASP light curves
for more eclipses, DR4 epoch photometry, eclipse-shape fits, and a spectroscopic-binary literature search by name. The 51
stars with no TESS light curve are unmeasured, not clear (G 11.5-12.1 stars are more often missing from 2-minute and
full-frame lists than slice 2's brighter stars: 51 of 160 against 21 of 160).

## Sources used
Gaia DR4 orbit list: the 2 Dec 2026 bulk-file copy from TTS-0152 (no new pull). Gaia DR3 neighbours, eclipsing-binary list and
spectroscopic orbits: **ESA's Gaia archive** (gea.esac.esa.int TAP, 4 Dec 2026 about 20:05-20:12 UTC; Heidelberg was not
tried). The first DR3 eclipsing-binary query form fails with HTTP 400 for these stars too (`s02` column); the join form in
`s02b` answered for all 18. The DR3 spectroscopic orbit for TIC 321043595 came from VizieR I/357/tbosb1 (Harvard copy) because
its DR3 id in the neighbour list differs by a neighbour's. TESS light curves, cut-outs and TIC ids: MAST through the cache
(local cache folder). Known-object lists: TOI/CTOI fetched 4 Dec 14:57 UTC, TCE file dated 26 Nov (`catalogue_fetched40.json`).
This README was written by the helper (not the Platform-credit draft), checked against the files named above.

## Hunch (a hunch, not a finding)
Three slices now give 40 of 142, 27 of 139 and 28 of 109 matches (about a quarter each time), against about 4% from decoy
periods, so Gaia's edge-on tilt keeps working as an eclipse finder on fainter stars too. 4 of the 7 leads that passed our sorting
rule already had a Gaia DR3 spectroscopic orbit at the same period, so most look like ordinary short binaries whose eclipses
were never listed; the valuable ones would be stars with no earlier orbit. A test: count how many of the 18 leads and of
slices 1 and 2's leads have a DR3 orbit, and see whether those with none are rarer than the stars' tilt predicts.

## Suggested test improvements
One hunch, now two runs: the TTS-0165 triage rule has no odd/even check. In this slice 3 of the 7 passes (TIC 124334373,
140710110, 95247597: 3/7, 95% range 16-75%) had odd and even depths more than 20% apart, and in TTS-0169 1 of 7 did
(`leads.csv`, `data/chance_test.jsonl`). It is a helper sorting script, not a DIPLO gate or a frozen cutoff, so no calibration
change is suggested. The cost of the 20% limit is unknown: it was not tested on stars that are real eclipsing pairs.
