# TTS-0176: Do Gaia DR4's short "wobble" orbits hide eclipsing star pairs? (slice 8, the faintest stars so far)

**Result: 9 of 103 measured stars dip in TESS at exactly Gaia's orbit period (upside-down check: 3 of 103; chance alone: about 2). 3 of the 9 are already in NASA's or the eclipsing-binary lists, 6 are not, and after the later checks 3 of those 6 hold up through the first round of checks. They are leads for eclipsing pairs, not candidates.** "In none of the lists we checked" never means new. Only 14 of the 160 stars have a NASA SPOC light curve at this brightness; 89 were measured on MIT's QLP full-frame light curves, and 57 have neither (unmeasured, not a pass). TRICERATOPS and ground-survey light curves were not run (unmeasured). No planet candidate was involved and no case was opened. This is Gaia focus line B24g, the eighth slice of TTS-0152 (slices 1-7: TTS-0152/TTS-0165, TTS-0169, TTS-0170, TTS-0172, TTS-0173, TTS-0174, TTS-0175).

## The idea in plain words
Gaia DR4 (released 2 December 2026) lists stars that it saw wobble on the sky because an unseen partner pulls on them. When the orbit is seen almost exactly edge-on and the two stars are close (orbits of 10-30 days), the stars may pass in front of each other, so the star dims once or twice every orbit. A pair that both wobbles and eclipses is valuable: the wobble gives the size and tilt of the orbit, the eclipses give the sizes of the stars, and together they give the stars' true masses. This slice looks at the next 160 stars on the list (Gaia G 13.72-14.90).

## Sample (data/sample.csv)
The same list as slices 1-7 (`TTS-0175/data/not_yet_searched.csv`): Gaia DR4 `nss_two_body_orbit` astrometric orbits of 0.5-30 days, inclination 88-92 degrees, minus stars Gaia itself lists as eclipsing. **Slice 8 = the next 160 brightest.** Each was matched to the TESS Input Catalog by position (DR4 position moved back to 2000 with Gaia's proper motion; 160 of 160 matched within 0.01"; MAST, 5 Dec 2026). 43 stars are left in `data/not_yet_searched.csv`.

## Light-curve sources
At this brightness almost no star has a NASA SPOC light curve (14 of 160). The same search was run on MIT's QLP full-frame light curves for the rest (`scripts/srch_qlp.py`; 89 of the 146 have one). The other 57 have no light curve in either archive (the archive answered "no light curve", it was not down), so they are **unmeasured**. The frozen cutoffs (semi 12.0, coherent 14.86) were kept and the upside-down run and 20 decoy periods per star were done the same way, so the chance rate is read per source. Source: `data/numbers.json` (`by_source`), `data/source.json`.

| Light-curve source | Stars | Dip at Gaia's period (real) | Upside down | Decoy periods matched (real / upside down) |
| --- | --- | --- | --- | --- |
| NASA SPOC (2-minute and TESS-SPOC full-frame) | 14 | 1 (7%, 95% range 1-31%) | 2 | 2 of 280 (0.7%) / 0 of 280 |
| MIT QLP | 89 | 8 (9%, 95% range 5-17%) | 1 | 41 of 1,780 (2.3%) / 13 of 1,780 (0.7%) |

With only 14 SPOC stars the SPOC row says almost nothing (two upside-down matches against one real one is within chance for such a small group).

## Method (scripts/; DIPLO 0.5.0, frozen `periodic_gates_v8`, nothing changed)
Identical to slice 7 (see TTS-0175/README.md): the toolkit's periodic search on each star's light curve, right way up and upside down with the same settings, periods 4.5-35 d, masking peaks above the frozen search cutoffs. A peak "matches" if it sits at Gaia's period, or half of it, within 1% or 3 Gaia errors; the chance rate comes from 20 made-up decoy periods per star. Then, on the matching stars: the TESS eclipsing-binary catalogue (Prsa+2022), the TESS Ten Thousand vetted list (Kostov+2025, VizieR J/ApJS/279/50 table3, Harvard copy; matched by TIC number or 3" position, from the fixed helper `tools/gaia_edgeon/`, first used in this slice), the SuperWASP list (nothing matched), VSX, the TOI/CTOI/SPOC TCE lists (period ratios n/m up to 10) and NASA's TESS-SPOC full-frame reports (fetched 5 Dec 2026 02:03 UTC; none of the 6 leads has one). On the 6 that these lists did not name: the chance test at Gaia's period (150 decoy periods) and eclipse counting (`s03`, QLP-aware), the triage rule (real-sky chance p of 0.05 or less, and either upside-down p above 0.10 or an upside-down search score at most half the real one, new in `helpers.passes_triage`; at least 3 eclipses at 3 sigma), the pixel test on the 5 that passed it (DIPLO `transit.pixels.run`), Gaia DR3 neighbours within 63" and the Gaia DR3 eclipsing-binary list within 120" (ESA's archive; no row at any lead), and a SIMBAD / ADS / VizieR / VSX look-up (`tools/literature.py`, results in `literature/`, read for all 6). The odd/even sorting rule (more than 20% difference between odd and even depths, unless the fit is at half Gaia's period: downgraded) is a helper rule, not a DIPLO gate.

## What we found (`data/stars.csv`, `data/leads.csv`, `data/leads_final.csv`, `data/numbers.json`)
| Class | Stars |
| --- | --- |
| Dips at Gaia's period, already a catalogued eclipsing binary (TIC 446709375: VSX eclipsing-type row at 18.87 d; TIC 189407474: TESS Ten Thousand vetted list, 10.7985 d) | 2 |
| Dips at Gaia's period, already in NASA's lists (TIC 159466872, TCE 12.7606 d, a loose 9:5 period ratio) | 1 |
| Dips at Gaia's period, in none of the lists the classifier checked (leads) | 6 |
| No dips at Gaia's period | 94 |
| No light curve in either source (unmeasured) | 57 |

Real stars matching: 9 of 103 (9%, 95% range 5-16%); upside down: 3 of 103 (3%, 1-8%). Decoy periods matched in 43 of 2,060 windows on real light curves (2.1%) and 13 of 2,060 upside down (0.6%), so about 2 real stars would match by chance (`data/numbers.json`). Earlier slices gave 40 of 142, 27 of 139, 28 of 109, 21 of 103, 18 of 84, 25 of 159 and 24 of 158.

**The 6 uncatalogued leads, by status** (details in `data/leads_final.csv`; pixel tests in `data/pix_*.json`):

| TIC | Source | Gaia orbit (d) | TESS pattern | Eclipses (3 sigma+) | Depth | Length (h) | Odd / even depth | G | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 238196823 | QLP | 15.213 | Gaia's period | 42 | 5.2% | 1.9 | 5.19% / 5.22% | 14.0 | **Holds up so far.** Target dims and holds 78% of the light in the Gaia list; centroid offset 1.0" over 33 sectors (single-sector error 1.0"). Upside-down p is 0.033, so it passes only on the "flipped score at most half" condition (flipped score 7.7 vs real 216). Gaia DR3 lists a rotation-variable row (VSX, no period), not an eclipsing binary. The cleanest case in this slice; 5% deep, so more likely a stellar eclipse than a planet-sized signal |
| 418827529 | QLP | 18.314 | Gaia's period | 5 | 5.4% | 3.6 | 5.16% / 5.82% | 14.2 | **Holds up so far** (target dims; target 60% of the light; centroid 3.6" vs 0.8" single-sector error: several times its error, the same caution as earlier slices). VSX has a Gaia rotation-variable row (8.77 d), not an eclipse period. Deep dips: more likely a stellar eclipse |
| 71719735 | QLP | 25.296 | Half the Gaia period, alternate dips very different | 4 | 1.5% (3.0% deep dips) | 1.0 | 0.10% / 3.03% | 14.3 | **Holds up so far** with a caution: only every other dip is deep, so the true period is probably Gaia's 25.3 d with one eclipse per orbit. Crowded (target 44% of the light); centroid 5.3" vs 7.0" error |
| 45883541 | QLP | 19.673 | Gaia's period | 6 | 2.2% | 6.0 | 2.20% / 2.24% | 13.7 | **Downgraded by hand (when in doubt, downgrade).** The pixel test picks the target, but the field is extremely crowded: 35 Gaia neighbours, target holds only 4% of the light and a G=10 star holds 87%. Only one sector of centroids |
| 323687228 | QLP | 25.227 | Gaia's period | 3 | 5.1% | 1.9 | 6.86% / 4.48% | 14.4 | Downgraded: odd/even differ by 35%. One literature query (VizieR, all catalogues within 2") failed twice, so that part of the look-up is unmeasured |
| 142280758 | QLP | 22.613 | Half the Gaia period | 5 | 0.19% | 14.4 | 0.30% / 0.05% | 14.0 | Not supported by the rule: chance p 0.185, upside-down p 0.79 |

The TESS Ten Thousand look-up hits at the leads are rows of its 900,000-star target list (table2), not eclipsing-binary claims; table3 (vetted binaries) matched only TIC 189407474.

## Not checked (so none of this is a result)
TRICERATOPS (about 70 minutes per star: **unmeasured** for the 3 leads that hold up and the 2 downgraded ones), ASAS-SN, ZTF, KELT and WASP light curves for more eclipses, DR4 epoch photometry, eclipse-shape fits, and Gaia DR3 spectroscopic-orbit (nss_two_body_orbit) rows at the stars. The 57 stars with no light curve in SPOC or QLP could be tried with TESScut full-frame cutouts (not run). Earlier leads from TTS-0169 to 0175 were not re-tested.

## Sources used
Gaia DR4 orbit list: the 2 Dec 2026 bulk-file copy from TTS-0152 (no new pull). Gaia DR3 neighbours and eclipsing-binary list: **ESA's Gaia archive** (gea.esac.esa.int TAP, 5 Dec 2026 about 02:10-02:15 UTC; the Heidelberg copy was not tried because ESA answered). TESS Ten Thousand and SuperWASP rows: **VizieR (Harvard copy)**; one literature query on TIC 323687228 failed on the Harvard copy twice and was not retried elsewhere (unmeasured). Light curves: **MAST** through a local cache (NASA SPOC and TESS-SPOC for 14 stars, MIT QLP for 89). NASA full-frame reports: MAST (fetched 5 Dec 2026 02:03 UTC). Write-ups by hand, not Haiku (the facts were still being produced).

## Hunch (not a finding)
If DR4's tilts were right, nearly every orbit of 10-30 days within 2 degrees of edge-on should eclipse. Only 9 of 103 measured stars (9%) dip at Gaia's period, about 7 percentage points above the chance rate (2.1%, `data/numbers.json`). The fraction has fallen from 24-28% for the brightest slices to 15% in slice 7 and 9% here, as the stars get fainter. So the fainter the star, the less likely a Gaia short orbit is a pair that eclipses; the faint-star orbits may be less reliable, or their partners faint or dark. A test would be to compare against Gaia DR3 spectroscopic orbits for the same stars. This stays a guess.

## Suggested test improvements
none. (The 57 stars without a light curve are missing data, not a test weakness.)
