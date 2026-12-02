# TTS-0152: Do Gaia DR4's short "wobble" orbits hide eclipsing star pairs? (slice 1)

**Result: 40 of 142 stars show dips in TESS at exactly Gaia's orbit period (upside-down check: 3 of 142; chance
coincidence alone: about 5). 25 of the 40 are already known (15 catalogued eclipsing binaries, 10 in NASA's lists),
and 15 are not in any list we checked. These 15 are leads:** "not in the lists we checked" never
means new, and the checks below that would settle them have not been run yet. No planet candidate was involved.

## The idea in plain words
Gaia DR4 (released 2 December 2026) lists millions of stars that it saw move back and forth on the sky because an
unseen partner pulls on them (an "astrometric orbit"). Gaia also measures the tilt of each orbit. When the orbit is
seen almost exactly edge-on and the two stars are close (orbits of 10-30 days), the stars may pass in front of each
other as seen from Earth, so the star dims once or twice every orbit. A pair that both wobbles and eclipses is
valuable: the wobble gives the size and tilt of the orbit, the eclipses give the sizes of the stars, and together
they give the stars' true masses. This search asks which of Gaia's edge-on short orbits eclipse in TESS, and which
of those are not yet in any eclipsing-star catalogue. It is Gaia focus line B7 of the hourly ledger.

## Sample (scripts/getG.py, scripts/tic.py; Gaia files read 2 Dec 2026 18:50-19:00 UTC)
- Gaia DR4 `nss_two_body_orbit`, read in full from ESA's bulk Parquet files
  (https://cdn.gea.esac.esa.int/Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit/, 1,788 files, 2.6 GB; Gaia's query
  services were overloaded on release day): 5,901,111 solutions.
- Astrometric orbit types (Orbital, AstroSpectroSB1, AstroSpectroSB2) with period 0.5-30 d: 34,929 stars (DR4's
  astrometric orbits start at 10 d, so in practice 10-30 d). OrbitalAlternative and OrbitalPoorlyConstrained
  solutions were left out as less reliable.
- Seen within 2 degrees of edge-on (Gaia inclination 88-92): 1,381 stars.
- Dropped 58 that Gaia itself already lists as eclipsing (DR4 `vari_eclipsing_binary`, 2,392,500 stars, read from
  the bulk files, or an eclipsing solution in the orbit table): 1,323 left.
- **Slice 1: the 160 brightest** (Gaia G 6.3-10.6, from DR4 `all_source_photometry`), matched to the TESS Input
  Catalog by position (DR4 position moved back to 2000 with Gaia's proper motion; all 160 within 0.02" and 0.06 mag).
  The other 1,163 are in `data/not_yet_searched.csv`, brightest first.

## Method (scripts/srch.py, analyse.py; toolkit DIPLO 0.4.0 unchanged)
1. **Search:** the toolkit's periodic search (`transit.periodic.search`) on every star's TESS light curve
   (SPOC 2-minute and TESS-SPOC full-frame, through the shared cache), right way up and upside down with identical
   settings, periods 4.5-35 d (covers Gaia's period and half of it), masking peaks above the frozen
   `periodic_gates_v8` search cutoffs (semi 12.0, coherent 14.86). 18 stars have no TESS light curve: *unmeasured*.
2. **Match rule (the same for real and upside-down runs):** a search peak above the frozen cutoff for its score
   type whose period equals Gaia's period, or half of it (two alike eclipses per orbit), within 1% or 3 times
   Gaia's period error, whichever is larger. An eclipsing pair repeats on exactly its orbit period, so no other
   ratio is allowed.
3. **Chance rate:** the same rule applied to 20 made-up "decoy" periods per star (10-30 d, seeded, away from any
   simple ratio of Gaia's period): real light curves 97 of 2,840 decoy windows (3.4%, 95% range 2.8-4.1%), upside-down
   21 of 2,840 (0.7%, 0.5-1.1%). So about 5 of 142 stars would match Gaia's period by chance.
4. **Catalogue checks** (scripts/cat40.py, ffi.py), for the 40 matching stars: TESS eclipsing-binary catalogue
   (Prsa+2022 TIC list), TOI/CTOI/SPOC TCE lists (`known.for_star`, period ratios n/m up to 10 within 0.3%; list
   dates in `data/catalogue_fetched40.json`), AAVSO VSX within 2', and for the leads NASA's TESS-SPOC full-frame
   detection reports at MAST (`known.ffi_check`, fetched 2 Dec 2026 19:25 UTC). The Gaia DR3 eclipsing-binary
   table within 2' was **not measured** (Gaia's query service did not answer); DR4's own eclipsing list was checked
   on the star itself only, not on its neighbours.

## What we found (`data/stars.csv`, `numbers.json`)
| Class | Stars |
| --- | --- |
| Dips at Gaia's period, already a catalogued eclipsing binary (TESS EB catalogue 12, VSX 3) | 15 |
| Dips at Gaia's period, already in NASA's lists (TOI/CTOI/SPOC TCE 7, TESS-SPOC full-frame report only 3) | 10 |
| Dips at Gaia's period, not in any list checked (lead) | 15 |
| No dips at Gaia's period | 102 |
| No TESS light curve (unmeasured) | 18 |

Real stars matching: 40 of 142 (28%, 95% range 21-36%); upside down: 3 of 142 (2%, 0.7-6.0%). That 25 known
eclipsing pairs turn up at Gaia's period, often to within 0.01%, shows the test works.

**The 15 leads** (period found in TESS vs Gaia; "two alike eclipses" means the TESS dips repeat every half orbit):

| TIC | Gaia orbit (d) | TESS (d) | Pattern | Dip depth | Dip length (h) | Gaia G |
| --- | --- | --- | --- | --- | --- | --- |
| 142088246 | 21.302 | 21.305 | one eclipse per orbit | 12.2% | 4.9 | 10.5 |
| 233206302 | 28.298 | 28.348 | two alike eclipses per orbit | 0.4% | 16.0 | 9.4 |
| 192198579 | 10.580 | 10.583 | two alike eclipses per orbit | 2.9% | 5.4 | 10.2 |
| 165428213 | 24.385 | 24.416 | one eclipse per orbit | 9.9% | 10.2 | 10.2 |
| 331507968 | 24.690 | 24.637 | one eclipse per orbit | 0.5% | 6.4 | 9.8 |
| 106627605 | 29.606 | 29.571 | two alike eclipses per orbit | 6.1% | 5.7 | 9.5 |
| 43770392 | 26.964 | 26.971 | one eclipse per orbit | 7.7% | 11.3 | 8.8 |
| 128720791 | 21.707 | 21.707 | two alike eclipses per orbit | 0.3% | 2.6 | 10.2 |
| 286926100 | 28.100 | 28.096 | two alike eclipses per orbit | 0.9% | 4.3 | 10.4 |
| 303358899 | 22.850 | 22.761 | one eclipse per orbit | 6.7% | 5.1 | 9.8 |
| 53417999 | 14.655 | 14.656 | two alike eclipses per orbit | 1.3% | 4.5 | 10.1 |
| 80452824 | 17.168 | 17.148 | two alike eclipses per orbit | 5.1% | 3.7 | 10.4 |
| 88725141 | 15.103 | 14.963 | two alike eclipses per orbit | 5.6% | 10.6 | 10.4 |
| 92199729 | 10.347 | 10.276 | one eclipse per orbit | 0.5% | 2.4 | 10.1 |
| 127495746 | 14.616 | 14.617 | one eclipse per orbit | 3.9% | 6.5 | 9.2 |

Depths are the search's box estimate on the cleaned light curve, so deep eclipses are underestimated. About 5 of
the 40 matches are expected by chance, most likely among the shallow (under 1%) or loosely matched leads
(TIC 92199729, 88725141, 303358899 differ from Gaia's period by 0.4-0.9%).

## What is not checked yet (so none of these is a result)
Which star in the TESS pixels dims (TESS pixels are 21" wide; a nearby eclipsing star could share the period only by
coincidence, but blends are common), odd/even and secondary eclipses (true period), the Gaia DR3 eclipsing list and
other surveys (ASAS-SN, ZTF, KELT, WASP), and the literature (`tools/literature.py`). An attempt to measure each
eclipse in a fixed fold (scripts/fold.py) gave depths that disagree with the search, so it was not used. Follow-up
queued in the hourly ledger.

## Suggested test improvements
None.

## Files
`data/sample.csv` (160 stars, DR4 orbit + TIC match), `data/search.jsonl.gz` (search output, real and upside down),
`data/matches.csv` (every matching peak), `data/catalogues40.csv`, `data/ffi_check.csv`, `data/stars.csv`
(one row per star with its class), `data/not_yet_searched.csv`, `numbers.json`. Verdict rows: sample
`gaia-dr4-edgeon-orbits-s1`, runs `_423d5d` (real) and `_8fa30c` (upside down). DR4 bulk files are not kept
(2.6 GB orbits + 0.4 GB eclipsing list; re-download with the URLs above).
