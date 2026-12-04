# TTS-0169: Do Gaia DR4's short "wobble" orbits hide eclipsing star pairs? (slice 2)

**Result: 27 of 139 measured stars dip in TESS at exactly Gaia's orbit period (upside-down check: 5 of 139; chance
alone: about 5). 16 of the 27 are already known to someone, 11 are in none of the lists we checked, and 5 of
those 11 hold up through the first round of checks (target star dims, at least 3 eclipses, not explained by chance).
They are leads for eclipsing pairs, not candidates.** "In none of the lists we checked" never means new.
TRICERATOPS, ground-survey light curves and eclipse-shape fits were not run (unmeasured). No planet candidate was
involved and no case was opened. This is Gaia focus line B24, the second slice of TTS-0152.

## The idea in plain words
Gaia DR4 (released 2 December 2026) lists stars it saw wobble on the sky because an unseen partner pulls on them. When
the orbit is seen almost exactly edge-on and the two stars are close (orbits of 10-30 days), the stars may pass in front
of each other, so the star dims once or twice every orbit. A pair that both wobbles and eclipses is valuable: the
wobble gives the size and tilt of the orbit, the eclipses give the sizes of the stars, and together they give the
stars' true masses. Slice 1 (TTS-0152, TTS-0165) looked at the 160 brightest such stars; this slice looks at the next
160 (Gaia G 10.65-11.53).

## Sample (data/sample.csv)
The same list as slice 1: Gaia DR4 `nss_two_body_orbit` (read from ESA's bulk files on 2 Dec 2026), astrometric orbit
types with periods of 0.5-30 days, inclination 88-92 degrees, minus stars Gaia itself lists as eclipsing (1,323 stars;
`TTS-0152/data/not_yet_searched.csv`). **Slice 2 = the next 160 brightest.** Each was matched to the TESS Input Catalog by
position (DR4 position moved back to 2000 with Gaia's proper motion; all 160 within 0.011" and 0.15 mag; MAST, 4 Dec
2026). 1,003 stars are left in `data/not_yet_searched.csv`.

## Method (scripts/; DIPLO 0.5.0, frozen `periodic_gates_v8`, nothing changed)
Identical to slice 1 (see TTS-0152/README.md): the toolkit's periodic search on every star's TESS light curve (SPOC
2-minute and TESS-SPOC full-frame), right way up and upside down with the same settings, periods 4.5-35 d, masking
peaks above the frozen search cutoffs (semi 12.0, coherent 14.86); a peak "matches" if it sits at Gaia's period, or half
of it, within 1% or 3 Gaia errors; the chance rate comes from 20 made-up decoy periods per star. Then, on the matching
stars: the TESS eclipsing-binary catalogue, VSX, TOI/CTOI/SPOC TCE lists (fetched 4 Dec 2026 18:46 UTC, period ratios
n/m up to 10) and NASA's TESS-SPOC full-frame reports (fetched 4 Dec 18:48 UTC). On the 17 that the first three lists
did not name (the full-frame reports then removed 6 of them): the chance test at Gaia's period with 150 decoy periods and eclipse counting (TTS-0165 `s03`), the triage rule from
TTS-0165 (real-sky chance p of 0.05 or less, upside-down p above 0.10, at least 3 eclipses at 3 sigma: a sorting rule
for follow-up, not a frozen gate), the pixel test on the 7 that passed it (DIPLO `transit.pixels.run`, TESScut images),
Gaia DR3 neighbours within 63", the Gaia DR3 eclipsing-binary list within 120", and a SIMBAD / ADS / VizieR / VSX look-up
(`tools/literature.py`, results in `literature/`).

## What we found (`data/stars.csv`, `data/leads.csv`, `numbers.json`)
| Class | Stars |
| --- | --- |
| Dips at Gaia's period, already a catalogued eclipsing binary or a variable at that period (TESS EB catalogue 3, VSX 4) | 7 |
| Dips at Gaia's period, already in NASA's lists (TOI/CTOI/SPOC TCE 3, TESS-SPOC full-frame report only 6) | 9 |
| Dips at Gaia's period, in none of the lists checked (leads) | 11 |
| No dips at Gaia's period | 112 |
| No TESS light curve (unmeasured) | 21 |

Real stars matching: 27 of 139 (19%, 95% range 14-27%); upside down: 5 of 139 (3.6%, 1.5-8.1%). The decoy periods
matched in 102 of 2,780 windows on real light curves (3.7%) and 4 of 2,780 upside down (0.14%), so about 5 real
stars would match by chance. Slice 1 gave 40 of 142 (28%). Some "known" matches are loose: the full-frame reports of
TIC 398073873 (3:2) and TIC 307361219 (8:5) are at related, not equal, periods, and TIC 37089434's VSX entry is a
rotating variable at a 7:5 ratio. We counted them as known on purpose (a missed duplicate is worse than a dropped lead).

**The leads after the first round of checks** (all: target star is the best host in the pixel test, no Gaia DR3
eclipsing-binary row at the star, the largest Gaia neighbour holds under 2% of the light except where noted; odd and even
eclipse depths agree within 8%, except TIC 292581590 at 18%):

| TIC | Gaia orbit (d) | TESS spacing (d) | Eclipses (3 sigma+) | Depth | Length (h) | Chance p real / upside down | Gaia G | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 78235958 | 12.279 | 12.279 | 6 | 1.1% | 3.6 | 0.007 / 0.17 | 11.0 | Lead, holds up so far |
| 32094209 | 11.954 | 11.954 | 5 | 1.2% | 6.0 | 0.007 / 0.80 | 10.8 | Lead, holds up so far |
| 81150287 | 16.847 | 16.847 | 3 | 5.6% | 3.6 | 0.007 / 0.99 | 11.1 | Lead, holds up so far |
| 189065754 | 12.364 | 12.364 | 5 | 0.47% | 3.6 | 0.007 / 0.25 | 10.8 | Lead, holds up so far (Gaia DR3 already had a spectroscopic orbit at 12.367 d) |
| 173468180 | 29.181 | 29.181 | 4 | 0.40% | 6.0 | 0.007 / 0.17 | 10.8 | Lead, holds up so far (Gaia DR3 already had a spectroscopic orbit at 29.180 d) |
| 292581590 | 11.295 | 5.648 (two alike eclipses) | 7 | 0.56% | 6.0 | 0.007 / 0.69 | 11.3 | **Downgraded:** already a catalogued unclassified variable (VSX GDS_J1557291-504810, ASAS-SN variables), Gaia DR3 orbit 11.2905 d; neighbour holds 14% of the light |

The smallest possible chance p is 0.0066 (1 in 151). TIC 78235958 and TIC 292581590 appear in the TESS Ten Thousand
eclipsing-binary paper's list of about 900,000 *unvetted* targets (Kostov+2025, VizieR table 2), not in its list of
vetted eclipsing binaries, so that is not a classification.

**A caution on the pixel test:** it says the target is the best host for all 7 stars, but its centroid check (information
only, no cut) shows offsets of 1.0-3.6" and, for TIC 81150287 (2.3" against 0.3" single-sector error), TIC 189065754
(1.0" against 0.3") and TIC 292581590 (2.1" against 0.3"), offsets several times their error. We read that as "still to
settle" and keep those two leads on the list only because the host fit, which compares every Gaia star in the pixels, is
the test DIPLO uses to decide.

**The 5 not supported:** TIC 422779278 passes the triage rule, but only every second dip is real (odd 1.80%, even
-0.11%): the true spacing is 46.17 d, twice Gaia's period, so it is not an eclipse at Gaia's orbit. TIC 114472503 has no
single eclipse at 3 sigma; TIC 76680431 (chance p 0.026) has none either; TIC 235663932 (p 0.17, 2 eclipses, dips 14 h long)
and TIC 419601096 (p 0.61, 2 eclipses, a G = 11.4 neighbour holds 37% of the light) fail the rule too.

## Not checked (so none of this is a result)
TRICERATOPS (about 70 minutes per star, over this run's time box: **unmeasured** for the 5 leads and TIC 292581590; a
1-5% eclipse is also stellar-sized, so a planet score would need care), ASAS-SN, ZTF, KELT and WASP light curves for
more eclipses, DR4 epoch photometry, eclipse shape fits, centroid shifts as a pass/fail (they are reported only: 1.0-3.6"
against single-sector errors of 0.3-2.6"), and a spectroscopic-binary literature search by name. The 21 stars with no
TESS light curve are unmeasured, not clear.

## Sources used
Gaia DR4 orbit list: the 2 Dec 2026 bulk-file copy from TTS-0152 (no new pull). Gaia DR3 neighbours, eclipsing-binary
list and orbit table: **ESA's Gaia archive** (gea.esac.esa.int TAP, 4 Dec 2026 about 18:55-19:00 UTC; TTS-0165 found
Heidelberg refusing DR3 queries that morning, so it was not tried). The first DR3 eclipsing-binary query form failed
with HTTP 400; the join form from TTS-0165 `s02b` answered for all 11 stars. TESS light curves, cut-outs and TIC ids:
MAST through the cache (local cache folder, because the shared-folder size walk stalled runs on 2 Dec). VizieR: Harvard
copy. The README was written by the helper; the Platform-credit draft was not used because every number here comes from
files that were still being produced.

## Hunch (a hunch, not a finding)
If Gaia's edge-on tilt had nothing to do with eclipses, about 5 of 139 stars would match Gaia's period by chance (decoy
rate, `numbers.json`); 27 did, and 16 of those are already known eclipsing or flagged by NASA, which suggests the
tilt is a good eclipse finder. A test: take the same kind of Gaia orbit with a tilt of 80-86 degrees and see whether the
match rate falls to about 4%. The leads' spectroscopic orbits (3 of 6 have a Gaia DR3 orbit at the same period) hint
that many are known binaries whose eclipses nobody listed.

## Suggested test improvements
One hunch, one case: the TTS-0165 triage rule has no odd/even check, so TIC 422779278 (odd 1.80%, even -0.11%) passed it
and only the pixel script's parity step caught that its true spacing is twice Gaia's. Adding an odd/even depth
agreement to that sorting rule would have removed 1 of 7 passes, and left the other 6 alone at an 8% limit (TIC 292581590,
at 18%, has two alike eclipses per orbit, so its odd/even depths are primary against secondary, a different test); this is a helper sorting script, not a
DIPLO gate or a frozen cutoff, so no calibration change is suggested.

## Files
`data/sample.csv`, `search.jsonl.gz` (every peak, real and upside down), `matches.csv`, `catalogues40.csv`, `ffi_check.csv`,
`stars.csv`, `chance_test.jsonl`, `pix_*.json` / `pixel_*.log`, `neighbours_dr3.csv`, `gaia_dr3_eb_cone.csv`, `leads.csv`,
`not_yet_searched.csv`, `literature/<TIC>/`, `numbers.json`, `scripts/` (run in the order: tic, srch, analyse, cat40,
classify, ffi, final, s03, s05, s04 via runpix.sh, s02, s02b, s06, verdicts_rec). Verdict rows: sample
`gaia-dr4-edgeon-orbits-s2` (runs `2026-12-04_gaia-dr4-edgeon-orbits-s2_4e0241` and `_6250bd`).
