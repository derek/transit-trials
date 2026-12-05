# TTS-0175: Do Gaia DR4's short "wobble" orbits hide eclipsing star pairs? (slice 7, QLP light curves for most stars)

**Result: 24 of 158 measured stars dip in TESS at exactly Gaia's orbit period (upside-down check: 3 of 158; chance alone: about 4). 2 of the 24 are already in NASA's or the eclipsing-binary lists, 22 are not, and after the later checks 1 of those 22 turned out to be a published vetted eclipsing binary. Of the remaining 21, 5 hold up through the first round of checks. They are leads for eclipsing pairs, not candidates.** "In none of the lists we checked" never means new. 122 of the 158 measured stars were measured on MIT's QLP full-frame light curves, because only 36 of the 160 have a NASA SPOC light curve at this brightness; 2 stars have neither (unmeasured). TRICERATOPS and ground-survey light curves were not run (unmeasured). No planet candidate was involved and no case was opened. This is Gaia focus line B24f, the seventh slice of TTS-0152 (slices 1-6: TTS-0152/TTS-0165, TTS-0169, TTS-0170, TTS-0172, TTS-0173, TTS-0174).

## The idea in plain words
Gaia DR4 (released 2 December 2026) lists stars that it saw wobble on the sky because an unseen partner pulls on them. When the orbit is seen almost exactly edge-on and the two stars are close (orbits of 10-30 days), the stars may pass in front of each other, so the star dims once or twice every orbit. A pair that both wobbles and eclipses is valuable: the wobble gives the size and tilt of the orbit, the eclipses give the sizes of the stars, and together they give the stars' true masses. This slice looks at the next 160 stars on the list (Gaia G 13.26-13.72).

## Sample (data/sample.csv)
The same list as slices 1-6 (`TTS-0174/data/not_yet_searched.csv`): Gaia DR4 `nss_two_body_orbit` astrometric orbits of 0.5-30 days, inclination 88-92 degrees, minus stars Gaia itself lists as eclipsing. **Slice 7 = the next 160 brightest.** Each was matched to the TESS Input Catalog by position (DR4 position moved back to 2000 with Gaia's proper motion; 160 of 160 matched within 0.007"; MAST, 4-5 Dec 2026). 203 stars are left in `data/not_yet_searched.csv`.

## Light-curve sources
At this brightness most stars have no NASA SPOC light curve (124 of 160). The same search was run on MIT's QLP full-frame light curves for those (`scripts/srch_qlp.py`, the QLP reader from TTS-0155; 122 of the 124 have one). The frozen cutoffs (semi 12.0, coherent 14.86) were kept and the upside-down run and 20 decoy periods per star were done on each curve the same way, so the chance rate is read per source. Source: `data/numbers.json` (`by_source`), `data/source.json`.

| Light-curve source | Stars | Dip at Gaia's period (real) | Upside down | Decoy periods matched (real / upside down) |
| --- | --- | --- | --- | --- |
| NASA SPOC (2-minute and TESS-SPOC full-frame) | 36 | 3 (8%, 95% range 3-22%) | 0 | 8 of 720 (1.1%) / 0 of 720 |
| MIT QLP | 122 | 21 (17%, 95% range 12-25%) | 3 | 77 of 2,440 (3.2%) / 13 of 2,440 (0.5%) |

## Method (scripts/; DIPLO 0.5.0, frozen `periodic_gates_v8`, nothing changed)
Identical to slice 6 (see TTS-0174/README.md): the toolkit's periodic search on each star's light curve, right way up and upside down with the same settings, periods 4.5-35 d, masking peaks above the frozen search cutoffs. A peak "matches" if it sits at Gaia's period, or half of it, within 1% or 3 Gaia errors; the chance rate comes from 20 made-up decoy periods per star. Then, on the matching stars: the TESS eclipsing-binary catalogue (Prsa+2022), VSX, the TOI/CTOI/SPOC TCE lists (period ratios n/m up to 10) and NASA's TESS-SPOC full-frame reports (fetched 4 Dec 2026 23:50 UTC; none of the 22 leads has one). On the 22 that these lists did not name: the chance test at Gaia's period (150 decoy periods) and eclipse counting (`s03`, QLP-aware), the TTS-0165 triage rule (real-sky chance p of 0.05 or less, upside-down p above 0.10, at least 3 eclipses at 3 sigma), the pixel test on the 14 that passed it (DIPLO `transit.pixels.run`), Gaia DR3 neighbours within 63" and the Gaia DR3 eclipsing-binary list within 120" (ESA's archive), the TESS Ten Thousand vetted list (VizieR J/ApJS/279/50 table3, Harvard copy; checked for the 14 that passed the rule), and a SIMBAD / ADS / VizieR / VSX look-up (`tools/literature.py`, results in `literature/`, all 22 read). The odd/even sorting rule (more than 20% difference between odd and even depths, unless the fit is at half Gaia's period: downgraded) is a helper rule, not a DIPLO gate, and the limit is ours.

## What we found (`data/stars.csv`, `data/leads.csv`, `data/leads_final.csv`, `data/numbers.json`)
| Class | Stars |
| --- | --- |
| Dips at Gaia's period, already in NASA's lists (TIC 290656244, TCE 5.9839 d, half of Gaia's period) | 1 |
| Dips at Gaia's period, already a catalogued eclipsing binary (TIC 307433122, Prsa+2022) | 1 |
| Dips at Gaia's period, in none of the lists the classifier checked (leads) | 22; 1 of them (TIC 359849910) is a vetted eclipsing binary in the TESS Ten Thousand catalogue, so 21 |
| No dips at Gaia's period | 134 |
| No light curve in either source (unmeasured: TIC 182046058, 318865245) | 2 |

Real stars matching: 24 of 158 (15%, 95% range 10-22%); upside down: 3 of 158 (0.6-5.4%), all on QLP light curves. Decoy periods matched in 85 of 3,160 windows on real light curves (2.7%) and 13 of 3,160 upside down (0.4%), so about 4 real stars would match by chance (`data/numbers.json`). Earlier slices gave 40 of 142, 27 of 139, 28 of 109, 21 of 103, 18 of 84 and 25 of 159.

**The 21 uncatalogued leads, by status** (details in `data/leads_final.csv`; pixel tests in `data/pix_*.json`; "target share" is the target's share of the light inside the Gaia DR3 neighbour list within 63"):

| TIC | Source | Gaia orbit (d) | TESS pattern | Eclipses (3 sigma+) | Depth | Length (h) | Odd / even depth | G | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 187939819 | QLP | 22.378 | Gaia's period | 7 | 1.08% | 9.6 | 1.08% / 1.08% | 13.4 | **Holds up so far** (target dims). Target share 46% of 100 neighbours; centroid shift 4.2" vs single-sector error 2.8" (several times its error: the same caution as earlier slices) |
| 392703069 | QLP | 21.974 | Gaia's period | 7 | 3.52% | 3.6 | 3.43% / 3.71% | 13.5 | **Holds up so far** (target dims). The deepest clean one; 3.5% dips are more likely a stellar eclipse than a planet-sized signal |
| 236382080 | SPOC | 14.721 | Gaia's period | 6 | 0.92% | 3.6 | 0.92% / 0.93% | 13.5 | **Holds up so far** (target dims, target holds 97% of the light). The cleanest case in this slice |
| 116161429 | QLP | 20.154 | Gaia's period | 7 | 2.12% | 9.6 | 2.25% / 1.98% | 13.5 | **Holds up so far** (target dims). Crowded: target share 24%, a G=12.5 star 39" away holds 62% |
| 310801672 | QLP | 10.146 | Half the Gaia period (5.07 d), alternate dips deep | 28 | 4.06% | 1.9 | 4.70% / 2.39% | 13.6 | **Holds up so far** but with a caution: target share only 9%, a G=11.4 star 62" away holds 72% of the light. The pixel test says the target dims; centroid 2.5" vs 1.2" error |
| 65023791 | QLP | 17.259 | Half the Gaia period, only every other dip deep | 4 | 0.50% (2.1% deep dips) | 6.0 | 2.08% / -0.02% | 13.4 | **Downgraded by the literature look-up:** it is in a published list of double-lined spectroscopic binaries (LAMOST medium-resolution survey, Zhang+2022, J/ApJS/258/26), so it is a known close pair. Whether anyone reported its eclipses is not checked |
| 71094031 | QLP | 14.128 | Gaia's period | 5 | 0.85% | 1.9 | 0.60% / 1.16% | 13.5 | Downgraded: odd and even depths differ by 48% |
| 53707592 | QLP | 11.768 | Gaia's period | 5 | 0.73% | 1.9 | 0.61% / 0.80% | 13.6 | Downgraded: odd/even differ by 24%; very crowded (88 neighbours, target share 15%) |
| 343997761 | QLP | 28.499 | Gaia's period | 6 | 1.15% | 3.6 | 1.03% / 1.38% | 13.7 | Downgraded: odd/even differ by 25% |
| 107090978 | QLP | 17.728 | Gaia's period | 3 | 2.31% | 3.6 | 3.69% / 1.29% | 13.3 | Downgraded: odd/even differ by 65%; crowded |
| 63894419 | QLP | 27.149 | Gaia's period | 3 | 2.45% | 6.0 | 3.02% / 1.97% | 13.4 | Downgraded: the pixel test says the dip is on a faint Gaia neighbour (G=19.7, 4.5" away), not the target |
| 256173404 | QLP | 15.354 | Half the Gaia period | 7 | 0.87% | 9.6 | 0.70% / 1.14% | 13.5 | Downgraded: the pixel test says the dip is on a faint neighbour (G=18.3, 19.7" away), not the target |
| 373516828 | QLP | 19.904 | Gaia's period | 4 | 0.32% | 1.9 | 0.36% / 0.30% | 13.3 | Pixel test unmeasured (control dip not recovered); shallow dips: not counted as holding up |
| 8 others | QLP / SPOC | 10-24 | | 1-6 | 0.4-7.4% | | | 13.3-13.7 | Not supported by the rule: chance p above 0.05, an upside-down match (TIC 176488735, p 0.10 on the edge; 200320624, upside-down p 0.06), or fewer than 3 eclipses (TIC 123757540, 213008843, 299351145, 126446741 have 1-2). 267999058 and 21953412 fail on chance (p 0.060 and 0.126) |

TIC 359849910 (not in the table): vetted eclipsing binary at 19.5646 d in the TESS Ten Thousand catalogue (Kostov+2025, VizieR J/ApJS/279/50 table3, Harvard copy), equal to Gaia's orbit period; the Prsa+2022 cross-match missed it. The look-up hits for the TESS Ten Thousand catalogue at other stars are rows of its 900,000-star target list (table2), not eclipsing-binary claims (table3 was queried for the 14 that passed the rule and has no other row).

## Not checked (so none of this is a result)
TRICERATOPS (about 70 minutes per star: **unmeasured** for the 5 leads that hold up and the 8 downgraded or unmeasured ones), ASAS-SN, ZTF, KELT and WASP light curves for more eclipses, DR4 epoch photometry, eclipse-shape fits, and Gaia DR3 spectroscopic-orbit (nss_two_body_orbit) rows at the stars. The Gaia DR3 eclipsing-binary table was measured through the join form of `s02b` (ESA); the plain form in `s02` fails with HTTP 400 as in earlier slices. The 8 "not supported" stars were not checked further. Earlier leads from TTS-0169 to 0174 were not re-tested.

## Sources used
Gaia DR4 orbit list: the 2 Dec 2026 bulk-file copy from TTS-0152 (no new pull). Gaia DR3 neighbours and eclipsing-binary list: **ESA's Gaia archive** (gea.esac.esa.int TAP, 5 Dec 2026 about 00:05-00:15 UTC; the Heidelberg copy was not tried because ESA answered). TESS Ten Thousand, ATLAS and spectroscopic-binary rows: **VizieR (Harvard copy)**, because the Strasbourg copy returned 404 to the astroquery route in earlier slices. Light curves: **MAST** through a local cache (NASA SPOC and TESS-SPOC for 36 stars, MIT QLP for 122). NASA full-frame reports: MAST (fetched 4 Dec 2026 23:50 UTC). Write-ups by hand, not Haiku (numbers came from files still being produced).

## Hunch (not a finding)
If DR4's tilts were right, nearly every orbit of 10-20 days within 2 degrees of edge-on should eclipse. Instead only 3 of 36 SPOC stars (8%) and 21 of 122 QLP stars (17%) dip at Gaia's period, about 7 and 14 percentage points above the chance rate (1.1% and 3.2%, `data/numbers.json`). The fraction is again far below "nearly every", and there are now seven slices in a row with the same picture, so many short astrometric orbits on faint stars probably have a dark or very faint partner, or tilts and periods that are not reliable at G 13.5. A test would be to compare against Gaia DR3 spectroscopic orbits for the same stars. This stays a guess.

## Suggested test improvements
1. **Cross-match misses the TESS Ten Thousand vetted list (table3), now in two independent slices.** TIC 359849910 here (and TIC 309706522 in TTS-0174) have Gaia's period in Kostov+2025 table3 but were not caught by the `cat40.py`/`classify.py` cross-match, which reads only Prsa+2022. Evidence: 2 of 43 uncatalogued leads over two slices (`data/numbers.json`, TTS-0174 README). **Likely.** Cost side: none measured; it only moves known stars out of the lead list. Cheapest fix: add J/ApJS/279/50/table3 to the cross-match and run `tools/literature.py` before the pixel step (the LAMOST double-lined binary hit for TIC 65023791 only appeared in the look-up too).
2. **The pixel test's control often fails on QLP stars.** 1 of 14 here (TIC 373516828, "control not recovered"), 2 to 3 of 11 in TTS-0174. **Hunch** (counts are small): QLP's 30-minute cadence may leave too few in-dip points for the control, so those leads stay unmeasured.
