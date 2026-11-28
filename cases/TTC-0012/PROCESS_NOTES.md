# Process notes: single-transit run (2026-11-26)

Purpose: every gate (with threshold) and every step that is new or changed for single-event searches,
so it can be merged into the transit-trial process guide. Gate names (K, C, P, A) are new; they do not
replace G0-G7 of the periodic runs.

## Sample (new star type, no overlap with the other runs)
- TESS-SPOC FFI light curves, sectors 1-86 (per-sector target lists).
- Sun-like dwarfs: TIC Teff 5200-6500 K, lumclass DWARF, 0.7 < R < 1.6 Rsun, distance < 150 pc,
  10.0 <= Tmag < 11.5 (fainter stars are mostly not 2-min targets, so Planet Hunters TESS
  mostly did not see them), TIC contamination ratio < 0.1, any number of sectors.
- 12,820 stars, 62,898 sector light curves. Disjoint from the M-dwarf runs (Teff < 3900) and the
  K-dwarf run (Teff < 5200).
- Downloads: run as 4 processes x 12 threads (one process with 32 threads was CPU-bound by FITS
  parsing and 10x slower). All cadences and the QUALITY column are kept so gates can see flagged times.

## Search (new: single events, not periodic)
- 30-min bins per sector, two-pass 2-day running median detrend (dips clipped in pass 2).
- Box filter slid over time at durations 2, 3, 4, 6, 8, 11, 15 h; >= 70% of the box must have data.
- Single-event statistic SES = box depth / robust scatter of all box depths of that duration in that
  sector. The scatter is measured, so red noise and systematics are included automatically.
- Up to 30 events per star with SES > 5, at least 1 day apart.
- Same search on every light curve turned upside down (the null run).

## Gates (each fail-closed; first failure is logged in data/triage_all.csv)
| Gate | What | Threshold |
|---|---|---|
| K0 | star not a TOI or CTOI host | ExoFOP lists fetched 2026-11-26 |
| K1 | no SPOC TCE with a transit within 0.3 d of the event | 133 TCE files |
| C0 | metrics could be computed | data at event time |
| C1 | common mode: not a busy time on this camera | Poisson p >= 0.01 for the number of other stars (same sector + camera) with an SES > 7 event of either sign within 0.2 d |
| C2 | data coverage | >= 70% inside, >= 60% in 1.5 x duration on each side |
| C3 | away from gaps and sector edges | >= 0.5 d |
| C4 | no pointing / desaturation / manual-exclude flags (bits 1,2,4,8,32,128) | none within event +- 0.1 d |
| C5 | background flat | abs(z) < 4 |
| C6 | centroid steady | z < 5 |
| C7 | symmetric (first half vs second half) | not (> 3 sigma AND > 30% of the depth) |
| C8 | no opposite-sign bump within 1 d (flare, jump, asteroid crossing) | not (2 bins > 4 sigma or 1 bin > 6 sigma), 30-min bins |
| C10 | quiet star | duration-binned scatter < 2.5 x white-noise expectation |
| C9 | local depth re-measured | >= 5 sigma |
| P1 | not stellar-sized | Rp < 24 Re |
| P2 | duration fits the star | shortest circular period from duration and density < 3000 d |
| A1 (NEW) | no known asteroid near the star at event time | SkyBoT cone search, VOTable output only (QUERY_STATUS must be OK), observer = TESS (MPC code C57), no asteroid V <= 19 within 3'; if C57 is unavailable for that epoch, geocentric with 20' radius (covers the TESS-Earth parallax); otherwise UNMEASURED (cannot pass) |
| SES | above the null | SES > maximum SES of the null run after all gates (30.9) |

Self-tests: `scripts/test_gates.py` makes every gate fail once with a synthetic light curve, checks a
clean synthetic transit passes, NaN / empty inputs fail, the search finds an injected dip and finds
nothing above SES 7 in a flat light curve. 21/21 pass.

## Steps added or changed in this run
1. NEW null for single events: the identical search and gates on flux-inverted light curves. The null
   maximum sets the detection threshold. Recomputed from raw output, not copied.
2. NEW finding: the inverted null was dominated by ASTEROIDS. 63 of 67 null "events" above SES 12 had a
   known asteroid (V 15-18) passing within 2-22" at that moment. Asteroids only brighten the aperture,
   but an asteroid crossing the BACKGROUND pixels makes a fake DIP (background over-subtracted).
   16 of 28 real dips above SES 12 had a known asteroid within 3' (e.g. Pales, V = 12.5, 117" away).
   Hence gate A1, applied identically to both runs. Before A1 the null maximum was SES 60;
   after A1 it is 30.9.
3. NEW gate C1 (common mode across stars on the same camera), set from the measured event rate
   (about 1.6 random coincidences expected within 0.2 d, so a fixed count would be wrong).
4. NEW gate C10 (quiet star): spotted / pulsating stars made most of the deep fake dips before it.
5. CHANGED C7: a deep clean transit slightly off-centre looked "asymmetric" at high SNR; now requires
   both > 3 sigma and > 30% of the depth, and the event centre is refined first. The ramp-shaped
   test case still fails.
6. CHANGED C8: a single 4-sigma 30-min bin within +-1 d happens by chance (~90 bins); now 2 bins > 4
   sigma or 1 bin > 6 sigma.
7. NEW injection-recovery (`scripts/inject.py`): 600 fake single transits (trapezoid, 3-12 h,
   500-10,000 ppm) in real light curves, run through search + gates (not A1). See numbers.md.
8. NEW for single transits, the period estimate: MCMC transit fit with our own stellar density
   (Gaia DR3 parallax + G + A_G, Andrae 2018 bolometric correction, Teff 5670 +- 100 K,
   M = 1.00 +- 0.06), circular orbit, and every period that would put a second transit into
   observed TESS data excluded.
9. NEW checks for single events: second pipeline (QLP SAP flux, its own aperture and background);
   light curves of all TESS-SPOC stars within 15' at the event time; Gaia DR3 RV amplitude over its
   3 epochs to limit a brown-dwarf / stellar companion (rough, assumed 0.07 km/s per-epoch error).
10. Pixel test: TESScut 21x21, per-pixel linear baseline, difference image fitted with a Gaussian PSF
    at each Gaia star (G < 17) within 150", proper motion applied; control = fake dip injected on the
    target at another time must come back on the target.
11. FIXED (same day): the first asteroid gate read SkyBoT's text output, which is EMPTY both for "no asteroids" and for some errors (e.g. "epoch not spanned" for observer C57, which happens intermittently). An error could therefore count as a pass. Now VOTable QUERY_STATUS is required, with a geocentric 20' fallback; re-run on all 95 events: 28 used the fallback, none unmeasured, null bar unchanged (30.9), TIC 193980106 still clean.
12. Gaia: the TIC GAIA column holds DR2 ids; use lccache.gaia_for_tic. Values used here came from a position cone and match DR3 2083119714778755840.
13. SIMBAD was unreachable from the sandbox (proxy 502) on 2026-11-26: recorded as UNMEASURED.

## Outcome
See ../single-transit/numbers.md and the report. One candidate (TIC 193980106) passes everything.
Two deep, short duos (TIC 66692069, TIC 92026919) pass the automatic gates but are 3-5% deep and
about 1.5 h long (V-shaped): most likely eclipsing binaries, not followed up here.
