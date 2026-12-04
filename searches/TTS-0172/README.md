# TTS-0172: Do Gaia DR4's short "wobble" orbits hide eclipsing star pairs? (slice 4)

**Result: 21 of 103 measured stars dip in TESS at exactly Gaia's orbit period (upside-down check: 3 of 103; chance alone:
about 2). 10 of the 21 are already known to someone, 11 are in none of the lists we checked, and 2 of those 11 hold up
through the first round of checks. They are leads for eclipsing pairs, not candidates.** "In none of the lists we checked"
never means new. 57 of the 160 stars have no TESS light curve (unmeasured, not clear). TRICERATOPS and ground-survey light
curves were not run (unmeasured). No planet candidate was involved and no case was opened. This is Gaia focus line B24c,
the fourth slice of TTS-0152 (slices 1-3: TTS-0152/TTS-0165, TTS-0169, TTS-0170).

## The idea in plain words
Gaia DR4 (released 2 December 2026) lists stars that it saw wobble on the sky because an unseen partner pulls on them. When
the orbit is seen almost exactly edge-on and the two stars are close (orbits of 10-30 days), the stars may pass in front of
each other, so the star dims once or twice every orbit. A pair that both wobbles and eclipses is valuable: the wobble gives
the size and tilt of the orbit, the eclipses give the sizes of the stars, and together they give the stars' true masses.
This slice looks at the next 160 stars on the list (Gaia G 12.12-12.54).

## Sample (data/sample.csv)
The same list as slices 1-3 (`TTS-0170/data/not_yet_searched.csv`): Gaia DR4 `nss_two_body_orbit` astrometric orbits of
0.5-30 days, inclination 88-92 degrees, minus stars Gaia itself lists as eclipsing. **Slice 4 = the next 160 brightest.**
Each was matched to the TESS Input Catalog by position (DR4 position moved back to 2000 with Gaia's proper motion; 160 of 160
matched within 0.006"; MAST, 4 Dec 2026). 683 stars are left in `data/not_yet_searched.csv`.

## Method (scripts/; DIPLO 0.5.0, frozen `periodic_gates_v8`, nothing changed)
Identical to slice 3 (see TTS-0170/README.md): the toolkit's periodic search on each star's TESS light curve (SPOC 2-minute
and TESS-SPOC full-frame), right way up and upside down with the same settings, periods 4.5-35 d, masking peaks above the
frozen search cutoffs (semi 12.0, coherent 14.86). A peak "matches" if it sits at Gaia's period, or half of it, within 1% or
3 Gaia errors; the chance rate comes from 20 made-up decoy periods per star. Then, on the matching stars: the TESS
eclipsing-binary catalogue, VSX, the TOI/CTOI/SPOC TCE lists (period ratios n/m up to 10) and NASA's TESS-SPOC full-frame
reports (fetched 4 Dec 2026 20:50 UTC). On the 11 that the lists did not name: the chance test at Gaia's period (150 decoy
periods) and eclipse counting (`s03`), the TTS-0165 triage rule (real-sky chance p of 0.05 or less, upside-down p above 0.10,
at least 3 eclipses at 3 sigma), the pixel test on the 3 that passed it (DIPLO `transit.pixels.run`), Gaia DR3 neighbours
within 63", the Gaia DR3 eclipsing-binary list within 120" (none for all 11), and a SIMBAD / ADS / VizieR / VSX look-up
(`tools/literature.py`, results in `literature/`). The slice 3 sorting rule is kept: a lead whose odd and even eclipse depths
differ by more than 20% is marked downgraded (a helper rule, not a DIPLO gate; the limit is ours, so it is a hunch).

## What we found (`data/stars.csv`, `data/leads.csv`, `numbers.json`)
| Class | Stars |
| --- | --- |
| Dips at Gaia's period, already a catalogued eclipsing binary (TESS EB catalogue 1, VSX 4) | 5 |
| Dips at Gaia's period, light from a known variable nearby | 1 |
| Dips at Gaia's period, already in NASA's lists (TOI/CTOI/SPOC TCE 3, TESS-SPOC full-frame report only 1) | 4 |
| Dips at Gaia's period, in none of the lists checked (leads) | 11 |
| No dips at Gaia's period | 82 |
| No TESS light curve (unmeasured) | 57 |

Real stars matching: 21 of 103 (20%, 95% range 14-29%); upside down: 3 of 103 (2.9%, 1.0-8.2%). The decoy periods matched in
42 of 2,060 windows on real light curves (2.0%) and 0 of 2,060 upside down, so about 2 real stars would match by chance
(`numbers.json`). Slices 1-3 gave 40 of 142 (28%), 27 of 139 (19%) and 28 of 109 (26%). The upside-down matches (3 here) again
run above the decoy rate (0 of 2,060 windows); we have not worked out why.

**The 3 leads that passed the sorting rule** (all: target star is the best host in the pixel test, no Gaia DR3 eclipsing-binary
row within 120"):

| TIC | Gaia orbit (d) | TESS pattern | Eclipses (3 sigma+) | Depth | Length (h) | Odd / even depth | Gaia G | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 285279362 | 12.001 | Gaia's period | 5 | 0.79% | 3.6 | 0.80% / 0.79% | 12.2 | Lead, holds up so far. No earlier Gaia DR3 orbit row found |
| 398286781 | 16.739 | Gaia's period | 10 | 0.74% | 3.6 | 0.80% / 0.71% | 12.4 | Lead, holds up so far. Gaia DR3 already has a spectroscopic orbit at 16.749 d (VizieR I/357/tbosb1) |
| 302341947 | 12.609 | Gaia's period | 4 | 1.80% | 6.0 | 2.32% / 1.48% | 12.4 | **Downgraded:** odd and even depths differ by 36%; a Gaia DR3 variable-classifier row and an ATLAS candidate-variable row sit at the star; a G = 13.4 neighbour 46" away holds 23% of the light |

The 8 not supported fail the sorting rule on chance (p above 0.05), an upside-down match, or having fewer than 3 eclipses at 3
sigma. **One of them needs a human look:** TIC 233095433 (Gaia orbit 12.773 d, G 12.1) has the strongest dips of the slice
(47 eclipses at 3 sigma, search score 290, real chance p 0.007, which is the floor of 150 decoys), equal odd and even depths
(0.73% / 0.76%) and no entry in any list we checked, but its upside-down chance p is also 0.007, so the rule drops it. A
quick fold on our search's reference time looked like a roughly 0.7% dip about half an orbit away from a weaker 0.17% one,
which would fit an eccentric eclipsing pair; we have not checked this properly, and its status stays **not supported by the
rule** until someone does (queued in the ledger). The odd/even percentages come from a fit at the best fixed period with 4-47
eclipses and no error bars, so the 20% limit is only a rough sort. TIC 233095433 was not run through the pixel test.

## Not checked (so none of this is a result)
TRICERATOPS (about 70 minutes per star: **unmeasured** for the 2 leads that hold up and the downgraded one), ASAS-SN, ZTF, KELT
and WASP light curves for more eclipses, DR4 epoch photometry, eclipse-shape fits, and a spectroscopic-binary literature search
by name. The 57 stars with no TESS light curve are unmeasured, not clear (57 of 160 here against 51 of 160 in slice 3 and 21 of
160 in slice 2: fainter stars are more often missing from the 2-minute and full-frame lists). Earlier leads from TTS-0169 and
TTS-0170 were not re-tested.

## Sources used
Gaia DR4 orbit list: the 2 Dec 2026 bulk-file copy from TTS-0152 (no new pull). Gaia DR3 neighbours and eclipsing-binary list:
**ESA's Gaia archive** (gea.esac.esa.int TAP, 4 Dec 2026 about 20:45-21:10 UTC; the Heidelberg copy was not tried because ESA
answered). The plain DR3 eclipsing-binary query form fails with HTTP 400 for these stars too (`s02` column); the join form in
`s02b` answered for all 11. Gaia DR3 spectroscopic orbits: **VizieR I/357/tbosb1 (Harvard copy)** because the DR3 id in the
ESA neighbour list for TIC 398286781 ends in ...624, while DR4 and VizieR give ...752 (so the ESA lookup by that id showed no
orbit; we did not work out why the two ids differ). TESS light curves, cut-outs and TIC ids: MAST through the cache (local cache folder). Known-object lists:
TOI/CTOI and TCE lists as fetched by `known.for_star` (`catalogue_fetched40.json`). This README was written by the helper (not
the Platform-credit draft), checked against the files named above.

## Hunch (a hunch, not a finding)
Four slices now give matches in a fifth to a quarter of the measured stars (40/142, 27/139, 28/109, 21/103) against 2-4% from
decoy periods, so Gaia's edge-on tilt keeps working as an eclipse finder on fainter stars. Only 2 of 11 uncatalogued matches
pass our first checks here and one of those two already has a DR3 spectroscopic orbit, so most look like ordinary short
binaries whose eclipses nobody listed. The upside-down control has now matched at Gaia's period in slices 2, 3 and 4 while the
decoy periods almost never match upside down, which may mean that a real signal at Gaia's period also leaves a small mirror
bump; a test would be to fold the upside-down matches and see whether their phase lines up with the real dips.

## Suggested test improvements
One hunch (1 star, so not enough on its own): the TTS-0165 triage rule's upside-down condition dropped TIC 233095433, the
strongest dip in this slice (47 eclipses, odd and even depths equal), because its upside-down run also beat every one of 150
decoy periods (p 0.007 both ways; `data/leads.csv`). The rule is a helper sorting script, not a DIPLO gate. Cost of loosening it
is not measured (it was not tested on known eclipsing pairs or on the other slices' 11-18 not-supported stars). The earlier
odd/even suggestion (TTS-0169, TTS-0170) is still open: 1 of 3 passes here (302341947, 1/3, 95% range 6-79%) had odd and even
depths more than 20% apart, bringing it to 5 of 17 passes over slices 2-4 (`leads.csv` of each).
