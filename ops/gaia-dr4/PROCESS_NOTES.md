# Process notes: Gaia DR4 searches (started 2026-11-26)

Purpose: every gate, threshold and process step, and every change relative to the TESS
planet runs (discovery-tess-planets/candidate2, candidate3), so it can go into the
transit-trial guide. Gate names: GA* = Gaia light-curve gates (see scripts/gaia_gates.py).

## Data and access (checked 2026-11-26)
- DR4 release 2 Dec 2026; data 2014-07-25 to 2020-01-20 (66 months). Light curves are
  DataLink-only: `epoch_photometry` (one point per field-of-view crossing, G/BP/RP, 7.2 TB)
  and `epoch_photometry_ccd` (the 9 separate G-band CCD measurements per crossing, 23 TB).
  Columns from the draft data model (dl/gaia-dr4-prerelease-draft-data-model.pdf).
- DR4 ships Gaia's own lists: `vari_planetary_transit` (1,007 candidates) and
  `vari_eclipsing_binary` (2.39 M). Both are novelty gates (GA0b).
- ESA archive (gea.esac.esa.int) currently answers every URL with a static placeholder
  page. Bulk files work at cdn.gea.esac.esa.int (S3 listing via gaia.eu-1.cdn77-storage.com);
  a Gaia/gdr4/ folder exists there but is empty. Heidelberg ARI TAP serves DR3 tables but no
  epoch photometry.
- NEW (coordinator, 2026-11-26): use the shared cache /mnt/project-files/shared-data
  (lccache) for all downloads from now on, incl. DR4 epoch photometry via lc.cached_url;
  lc.FetchError = "unmeasured". The DR3 test light curves (data/dr3lc/) were fetched before
  the cache existed, by scripts/fetch_dr3.py (185 bulk files, kept only the 214 DR3
  candidates + 400 random stars per file).

## Known-answer set
- The 214 DR3 Gaia transit candidates: 181 match a TOI within 3" (168 known planets),
  174 match a confirmed transiting planet. Truth periods from TESS (data/dr3_cands_truth.csv).
  Gaia-1b (DR3 3026325426682637824) and Gaia-2b (DR3 1107980654748582144) are in it.

## Lesson 1 (2026-11-26): Gaia-only periods are usually wrong
On DR3 sampling (median ~50 points over 34 months), our search put the TESS period at the
top for 7% of the known hot Jupiters (19% within the top 10 peaks); Gaia DPAC's own published
DR3 periods matched TESS for 12%. The dips are real (SNR at the true ephemeris often > 10),
but 2-4 dip points fit many periods. Consequence for the design:
- the Gaia stage is a DIP-STAR finder that outputs a short list of allowed periods;
- the period must come from independent data (TESS FFI, ZTF): gate GA8;
- DR4's doubled baseline and point count is expected to help; measured by injection tests.

## Search (scripts/gaiats.py)
- Relative G flux; slow trend removed with a +-30 d running median (+-5 d ate ~25% of the
  depth, because a Gaia visit holds only a handful of points); dips are never clipped;
  only > 5 sigma brightenings dropped; errors inflated to the robust scatter.
- Box search over windows that start at real data points (exact maximum, O(N) per trial
  period); duration tied to the star's density (central duration and half of it);
  frequency step keeps phase drift over the baseline < duration/3; P = 0.4-20 d.
- A window must contain >= MIN_EVENTS separate transit events (cycle numbers), so one
  outlier can never be a detection. Top 10 distinct peaks kept for the GA8 period check.

## Gates (scripts/gaia_gates.py) and self-tests (scripts/test_gaia_gates.py)
See the docstring of gaia_gates.py for the full table (GA0-GA8). NEW vs TESS runs:
GA3 Gaia scanning-law periods (6 h spin harmonics, 63 d precession harmonics);
GA4 per-CCD consistency (DR4 only: a real dip shows in >= 7 of 9 CCDs of the same crossing,
a cosmic ray or bad column does not); GA5 colour (BP/RP depth must match G);
GA7 Gaia close-neighbour/blend indicators (RUWE, ipd_frac_multi_peak).
- Self-test result 2026-11-26: all 23 gates go red on purpose. The fail-closed test caught
  two real bugs before any data were run: (1) Python min(8, NaN) returns 8, so a missing
  half-series SNR passed GA1; (2) a missing VSX / neighbour answer passed because
  `not None` is True. Both fixed (explicit `is False` / both-values checks).

## Hidden-companion checks
- Predictions for the 6 stars written BEFORE DR4: companion_predictions.md.

## Lesson 2 (2026-11-26): injection tests (scripts/inject.py, data/inject_v1.csv)
Real DR3 time stamps + per-point errors of 1,666 quiet DR3 stars; DR4-like = DR3 times plus a
copy shifted by 1,038 d (approximation; the true DR4 scanning law past 2017-05 is not public).
No-transit trials: max SNR 5.4 (DR3) / 5.7 (DR4-like) over 60 trials each; the real cutoff
must come from the flipped-light-curve null over the full DR4 sample (expected higher, ~7).
Sun-like star, depth 1-3%: SNR > 7 in 23-33% (DR4-like) vs 27% (DR3); true period in top 10
for 30-37% (DR4-like) vs 20-23% (DR3). Depth 0.3%: ~0-10%. M dwarf (density 10 g/cc): true
in-transit points median 1-2 even in DR4, period top-10 <= 7%.
CHANGED plan: priority on faint FGK stars with a joint Gaia+TESS period check (PLAN.md).

## Search 2 (wobble) known-answer test (scripts/wobble.py)
DR3 NSS orbits with possible companion < ~0.08-0.1 Msun (ADQL cut on a0/parallax vs period;
Heidelberg sync TAP caps results at 100,000 rows, so the cut is done server-side): 871 orbits.
11 match known RV planets/brown dwarfs at the same period; masses agree within 0-40%
(e.g. HR 810 b 6.3 vs 6.2 MJ, Gaia-5b 22.5 vs 20.9 MJ, HIP 66074 b 7.3 vs 5.0 MJ).
M1 here is from an approximate absolute-G table; DR4 FLAME masses will replace it.

## Added 2026-11-26 (coordinator, from the single-transit run)
- Two more hidden-companion targets: TIC 193980106, TIC 66692069 (companion_predictions.md).
- NEW gate GA3b: no known asteroid at any in-transit Gaia epoch (scripts/asteroids.py, SkyBoT,
  observer code 258 = Gaia). Implementation lessons: SkyBoT's text output returns an EMPTY body
  both for "no asteroids" and for a failed query, so it cannot be trusted; the VOTable output
  carries QUERY_STATUS=OK even when empty, so that is used. Positive control: asteroid
  1996 JF7 found at 139" (86.0, +20.0, JD 2457389.5); no in-transit epochs, NaN time or
  any error = unmeasured (gate cannot pass). Gate self-test now 24/24.
- PITFALL: TIC's GAIA column can be a DR2 id that does not exist in DR3 (TIC 193980106);
  lccache.gaia_dr3 then returned NaN silently. Fixed in lccache (2026-11-26): use lc.gaia_for_tic(tic).

## Search 4 (black holes) design, 2026-11-28
- Lessons from BH1/BH2/BH3 papers and DR3 data: docs/gaia_dr4_black_holes/README.md (repo).
- DR3 rehearsal (blackholes/dr3_rehearsal/): 1,902 of 169,227 DR3 orbits have fM > 0.3 Msun; gates leave only BH1, BH2;
  7/7 known answers right. Two draft rules dropped on DR3 before freezing (half-year period cut killed BH1; four-star
  light test killed BH2's giant). Fail-closed test caught 2 bugs (missing period error treated as 0; NaN neighbour flag passed).
- PITFALL: DR3 FLAME mass for BH2's giant is 2.6 Msun (true 1.07): for giants use 0.6 Msun as the lower mass.
- PITFALL for Search 1: GA7's RUWE < 1.4 is right for transits but would delete every known black hole host; never reuse it here.

## Lesson 3 (2026-11-28, hourly run TTS-0062): GOST look times
ESA's Gaia Observation Forecast Tool (https://gaia.esac.esa.int/gost/GostServlet?ra=..&dec=.., ~4 s per star,
covers 2014-07-25 to 2025-07-01) matches real DR3 epoch photometry for 200 pool stars: 97.1% of DR3 points sit on a
forecast field-of-view transit (within 7 min), 87.1% of forecast transits became a DR3 point (per star 61-97%,
median 90%). Expected DR4 points per star (median) 84 vs 92 in the inject_v1 shifted-copy stand-in. Use GOST
times thinned at each star's own keep rate for DR4 fake transits (repo searches/TTS-0062/scripts/s03_inject.py).
The rerun of the fake-transit test with these times (2,400 trials) did not fit an hourly run (~5 s per DR4-length
trial with 4 workers); ledger A5b.

## Lesson 3b (2026-11-28, hourly run TTS-0063): fake-transit rates with GOST look times
1,200 trials (repo searches/TTS-0063, numbers.json): 100 per depth x 3 look-time modes, half on G < 17 templates.
Found with true period in top 10 and SNR above own upside-down null max (5.5 DR3 / 6.0 shift / 5.8 GOST):
G < 17, 1% deep: 15/50 DR3 (19-44%), 24/50 shift, 24/50 GOST (35-61%); 3%: 14/50, 27/50, 26/50 (39-65%).
G >= 17: 1% 0-1/50, 3% 4/50 DR3, 9-10/50 DR4. 0.3% dips: <= 6/50 anywhere. Shift stand-in == GOST within ranges,
so Lesson 2's estimates stand; Search 1's known-planet recovery on release day should be compared with these.
Sun-like vs M dwarf (GOST, G < 17, 1%): 18/25 vs 6/25. White noise only: real rates will be lower.

## Searches 5-6 (giant planets, brown dwarfs by wobble) design, 2026-11-30
- Plans: giants/prereg_gp_v1.yaml, browndwarfs/prereg_bd_v1.yaml; known answers wobble/known_answers_v1.yaml (Unger et al.
  2023 joint Gaia+RV true masses, NASA archive). Training set: DR3 orbits with fM < 0.02 Msun (36,516 solutions, ARI TAP,
  wobble_dr3_rehearsal/). Single-star main sequence for the over-brightness test: wobble/ms_locus_dr3_50pc.csv.
- PITFALL: drawing the four Thiele-Innes elements independently (as the Search 4 rehearsal does, fine for huge orbits)
  overstates a0 errors several-fold for small orbits, because it ignores their correlations (BD-17 63 b: a0/sigma 1.7 by
  independent draws vs DPAC significance 9.5). Searches 5-6 use DPAC's significance (full covariance) for the a0 error.
- Design changes on DR3 before freezing (all recorded in the plans' design_history_on_DR3):
  (1) Halbwachs a0 and eccentricity precision cuts dropped: they removed GJ 876 b (61 d, a well-known planet) and only
      1.7% of orbits; whether an orbit is real is tested by our own refit (W6) instead. Parallax cut kept.
  (2) One-year artefact window narrowed from 5% to 2%: Gaia-5 b (358.6 d, confirmed with RVs) sits 2.1% from a year.
  (3) Over-brightness: 0.6-1.5 mag over the single-star sequence fails only when also > 2x the single-star scatter at
      that colour, else unmeasured: GJ 876 (metal-rich single M dwarf) is 0.67 mag over, inside the M-dwarf spread.
  Each is motivated by a known star (motivated_by in the plans); DR4 is the test.
- W6 self-test (wobble/w6_selftest.json): planted 3 MJ planet (a0 0.40 mas, 0.1 mas per transit, GOST look times) and
  40 MJ brown dwarf pass; time-shuffled copy and no-orbit star fail. Note the shuffled planet star came close (dchi2 108
  vs shuffled max 122): the W6 control (100 single stars) on DR4 measures how often noise passes.
- TESS transit-window check self-test: planted 1% x 4 h dip in a predicted window found (SNR 41 vs null max 3.9);
  no dip / dip outside window / no data -> no lead or unmeasured.
  (4) Stars more than 1.0 mag under the single-star sequence (white dwarfs, subdwarfs) get no table mass and W3
      unmeasured: the first DR3 pass gave white dwarfs M-dwarf masses.
  (5) W3 part (c), the "twin star" check: a pair of ordinary stars can reproduce both the small wobble (their light
      centres nearly cancel) and the small over-brightness, especially around M dwarfs. If such a pair fits, W3 stays
      unmeasured unless Gaia's speeds agree (W4 pass). DR3 Weak candidates fell from 768 to 263 (brown dwarf range)
      and 10 to 4 (planet range); recovery still passes.
- DR3 rehearsal result (dr3_run/, 10:20Z, about 5.5 minutes including 594 neighbour cones): written into both plans'
  dr3_rehearsal_result.

## GA8 written and frozen, 2026-12-01 (thread "Write the DR4 TESS check (GA8)")
GA8 ("does TESS show the dip Gaia found, at a period Gaia allows?") had a name but no code. Written before DR4,
while no DR4 data exist: rule `ga8/ga8_v1.yaml`, code `scripts/ga8_tess.py`, self-test `scripts/test_ga8_tess.py`
(18 tests: every outcome and every pass condition made to happen on purpose), known answers
`scripts/ga8_known_answers.py` -> `ga8/known_answers_v1.csv/.json`; hashes in `ga8/HASHES.txt`.
- Light curve: TESS-SPOC, else QLP (KSPSAP, DET_FLUX where missing), else our own from 15x15 TESScut cutouts with
  the TTS-0041/0051 recipe (differences: a broken or all-blank sector is skipped, non-positive flux is NaN).
- Cleaning: DIPLO prep (pinned) with its 20-sigma down-clip removed, real and upside-down alike.
- Box search within +-0.5% of each of Gaia's top 10 peaks x (1, 2, 1/2, 3, 1/3).
- PASS: SNR >= 7.1, >= the run's highest upside-down SNR (event-checked; stars worse upside down set aside),
  >= own upside-down SNR + 3, dip present in most single crossings (median >= half the folded depth, >= 3),
  depth >= 1/4 of Gaia's depth diluted by TIC contratio (3 if missing). FAIL: 3-sigma limit below 1/4 of that
  expected depth at every allowed period (needs contratio). Anything else, or no data: unmeasured (cannot pass).
- Two rule changes came from the first known-answer run (both before DR4, on DR3 test stars): (1) DIPLO prep had
  removed every in-transit point of known planet TIC 367366318 (deep dips > 20 sigma are dropped as wild points),
  so GA8 keeps them; (2) a plain run maximum let one broken TESScut light curve (TIC 341299943, upside-down SNR 338)
  block every planet, so stars worse upside down than right-way-up no longer set the bar (motivated_by
  TIC 341299943). The event check and depth check were added after the self-test showed a strong dip at another
  period can score high at a Gaia-allowed one.
- Known answers (DR3 Gaia transit candidates, final rule): 12 of 12 known planets whose Gaia period is the true one
  or a harmonic PASS (95% range 76-100%); 3 of 4 pushed through our own TESScut light curve PASS (the 4th,
  TIC 341299943, has a broken cutout light curve: unmeasured, not fail); of 14 stars TTS-0041 found TESS rules
  out, 0 pass (under 3/14), 8 fail, 6 unmeasured; of 4 planets whose Gaia period is a non-harmonic ratio,
  2 pass via a harmonic, 2 unmeasured, 0 fail. Run cutoff 11.7. Each star takes 1-20 s once its light curve is
  loaded (TESScut download ~10-40 s more).
- Limits: the known planets are bright (G ~12-13); DR4 Search 1 stars are G 13.5-16.5, mostly TESScut-only and
  often without a TIC contratio, so expect more 'unmeasured' there. A planet whose true period is not among
  Gaia's allowed periods cannot pass GA8 (by design of the plan). ZTF is not built: no ZTF route = unmeasured.
