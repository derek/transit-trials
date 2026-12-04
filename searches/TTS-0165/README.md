# TTS-0165: Settling the 15 Gaia-orbit eclipse leads from TTS-0152 (Gaia focus line B23)

**Result: 5 of the 15 leads hold up through the first round of checks, and only one of those, TIC 165428213, is not
already known as something else. It is a lead, not a candidate: three eclipses of about 2% at exactly Gaia's orbit
period, on the star itself, in no list we checked. The other 10 are not supported.** "In no list we checked" never
means new, and TRICERATOPS and the ground-survey light curves were not run (unmeasured). No planet candidate was
involved and no case was opened.

## The idea in plain words
TTS-0152 found 15 stars whose TESS brightness dips at the same period as the orbit Gaia DR4 measured for them (Gaia
sees each star wobble because an unseen partner pulls on it). If the pair is seen edge-on, the two stars can pass in
front of each other. This run asks which of those 15 dips are real eclipses of that pair, and which are chance,
starspots, a different star in the same TESS pixel, or already known.

## What we did (scripts/, data/)
1. **Chance test at Gaia's period** (s03, `data/chance_test.jsonl`). A box search of each star's cleaned TESS light
   curve at Gaia's period (plus or minus 3 times Gaia's error), compared with the same search at 150 made-up
   "decoy" periods between 10 and 30 days, right way up and upside down. The p value is the share of decoy periods
   with a signal at least as strong; the smallest possible value is 0.0066 (1 in 151). Eclipses were counted
   one by one (3 sigma or more) and the depth at phase 0.5 was measured.
2. **Triage rule** (s05): real-sky p of 0.05 or less, upside-down p above 0.10, and at least 3 separate eclipses.
   *The helper set these cut-offs on 4 Dec after seeing the p values and applied them to all 15 alike. It sorts
   leads for follow-up; it is not a frozen gate and changes no calibration file.* 5 of 15 pass (33%, 95% range 15-58%).
3. **Which star dims** (s04, DIPLO 0.5.0 `transit.pixels.run`, TESScut images) on the 5 that passed.
4. **Neighbours and lists:** Gaia DR3 stars within 63" (largest share of the light any neighbour holds, which
   caps the dip it could cause), Gaia DR3 eclipsing-binary list within 120", and the literature look-up
   (`tools/literature.py`: SIMBAD, ADS, VizieR, VSX; results in `literature/`).

## What we found (`data/leads.csv`)
| TIC | Gaia orbit (d) | Dips | Chance p (real / upside down) | Which star dims | Known already? | Where it stands |
| --- | --- | --- | --- | --- | --- | --- |
| 165428213 | 24.385 | 3 eclipses, 1.7-2.1%, about 14 h | 0.007 / 0.37 | target (pass) | no listing, no star-specific paper | **Lead, holds up so far** |
| 53417999 | 14.655 | 3 eclipses, about 2.2%, one per orbit | 0.026 / 0.75 | target (pass) | Gaia DR3 pulsating-star variable | Lead; downgraded, pulsation could confuse |
| 128720791 | 21.707 | 3 eclipses, about 0.43%, 1.9 h | 0.007 / 0.43 | target (pass) | known double-lined spectroscopic binary (Gaia DR3, LAMOST) | Known binary; eclipses were not in the lists |
| 192198579 | 10.580 | 9 eclipses, about 0.4%, one per orbit | 0.007 / 0.77 | unmeasured (control failed) | no | Not settled: a G=12.1 star 13" away holds 13% of the light and could make this dip |
| 127495746 | 14.616 | 5 eclipses, about 0.13% | 0.026 / 0.86 | fit points to a G=20.3 star 14" away, too faint to cause it, so doubtful; counted as fail | in the CDIPS candidate eclipsing-binary table (HD 63486, peculiar star) | Known |
| other 10 | | | | | | Not supported (below) |

**The 10 not supported:** TIC 43770392, 303358899, 286926100 and 88725141 also show a signal at Gaia's period on the
*upside-down* light curve (p 0.007, 0.007, 0.007, 0.020), so starspots or the instrument can make it. TIC 233206302
has 21 eclipses but its upside-down p is 0.066, just under the 0.10 rule: the closest call, downgraded. TIC
142088246 (p 0.64) and 80452824 (p 0.066) look like chance. TIC 106627605, 92199729 and 331507968 have fewer than 3
eclipses at 3 sigma (0, 0 and 2). The dip depths quoted in TTS-0152 (up to 12%) were rough box estimates on a few
points; for TIC 142088246 the cleaned data show at most about 0.8%.

## Not checked (so none of this is a result)
TRICERATOPS (about 70 minutes per star; **unmeasured** for TIC 165428213 and 53417999), ASAS-SN, ZTF, KELT and WASP
light curves, DR4 epoch photometry, odd/even depths (only 3 eclipses), eclipse shape fits, and the VizieR
all-catalogue look-up (the Harvard copy gave an error for 3 stars, so "no paper found" is unmeasured evidence).
Follow-up queued in the hourly ledger.

## Sources used
Gaia DR3 neighbours, eclipsing-binary list and orbit table came from **ESA's Gaia archive** (gea.esac.esa.int),
fetched 4 Dec 2026 about 15:00-15:15 UTC: the Heidelberg copy refused the same queries that morning (error "unresolved
identifier gaia_source"), so the same DR3 data came from ESA (`lccache.GAIA_TAP` set to ESA for the pixel test and
`s02`/`s02b`). TESS light curves and cut-outs through the shared cache. `s01` (a first fold on the search's own
timing) gave tiny depths because the search timing is only a rough phase; it was replaced by `s03` and kept for
the record.

## Suggested test improvements
None.

## Files
`data/leads.csv` (one row per lead), `data/chance_test.jsonl`, `data/pixel_*.json/.log`, `data/neighbours_dr3.csv`,
`data/gaia_dr3_eb_cone.csv`, `literature/<TIC>/` (look-up results for the 5), `numbers.json`. Verdict rows: sample
`gaia-dr4-edgeon-orbits-s1`, run `2026-12-04_gaia-dr4-edgeon-orbits-s1_1e6f90`. DIPLO 0.5.0; frozen
`periodic_gates_v8` and `deep_tests_v8` unchanged. The README was written by the helper: the Platform-credit draft
hit its length limit.
