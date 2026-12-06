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

## Release day, 2 Dec 2026: DR4 data-model deviation (logged as found)
- 11:11 UTC mirror_probe: DR4 live on ARI Heidelberg and ESA. ARI lacks some tables (ap_xp, bh_two_body_orbit,
  gaia_exoplanet_candidates); ESA has them. dayone_bh.py falls back mirror by mirror.
- FOUND: DR4 nss_two_body_orbit (5,901,111 rows) has NO nss_solution_type column (it is `solution_type`, as the
  script already expected) and, more importantly, Thiele-Innes elements are filled ONLY for the 132,616
  'OrbitalAlternative' rows. 'Orbital' (3,411,353), 'AstroSpectroSB1' (253,233), 'OrbitalPoorlyConstrained'
  (540,552) and 'VIMO' (200) give Campbell elements (semi_major_axis = a0 in mas, inclination, arg_periastron,
  pos_ascending_node, with errors). The day-one scripts selected `a_thiele_innes IS NOT NULL`, so the first
  Search 4 pass silently saw only OrbitalAlternative rows (1,511 with fM > 0.3, 0 passing; it then crashed on the
  empty result). Kept in blackholes/dr4_run_attempt1_ti_only/ for the record; nothing judged from it.
- FIX (no cutoff changed): dayone/dr4_campbell.py converts Campbell -> Thiele-Innes with the standard formulas
  and propagates the Campbell errors by Monte Carlo (correlations ignored, like the DR3 recipe). Round-trip test:
  a0 and inclination recovered exactly for 1,000 random orbits. The prereg says "every solution type that has
  Thiele-Innes elements (Orbital, AstroSpectroSB1 and DR4's new types)", so all Campbell types are included;
  quality gates (GB0 / W0) decide, not the type. Campbell rows are fetched in source_id slices with a 90,000-row
  guard, because ARI's sync endpoint silently caps at 100,000 rows. Rows carry elements_from='campbell'.
  Originals kept as dayone/*.orig-20261202. Same adapter added to dayone_wobble.py (Searches 5-6).
- Search 4 counts with fM > 0.3 Msun: OrbitalAlternative 1,511 (Thiele-Innes) + Orbital 62,998 + AstroSpectroSB1
  13,308 + OrbitalPoorlyConstrained 11,627 + VIMO 17 (Campbell).
- Release-day load: ARI sync returned 502 during concurrent heavy queries; run one heavy query at a time.
- 12:54 UTC: all 87,950 Campbell orbits downloaded (row count = the archive's own COUNT, 87,950) + 1,511 Thiele-Innes
  = 89,461 orbits with fM > 0.3. Cheap gates GB0-GB2: 17 pass. By position, Gaia BH1 (Orbital, P 185 d),
  BH2 (Orbital, P 1277 d) and BH3 (AstroSpectroSB1, P 4143 d) are all among them; all three are Campbell rows, so
  without the converter the recovery test would have had nothing to recover. DR4 source_id for BH1/BH2/BH3 equals
  the DR3 number here (still matched through dr3_neighbourhood as the rules say).
- FIXES during the outage (no cutoff changed): resumable part cache (dayone/campbell_cache/), every TAP query makes
  up to 6 rounds over the mirrors with growing waits; empty top source_id slices dropped before concat (they made
  all columns text); neighbour check no longer crashes when the magnitude is missing (-> GB6 unmeasured);
  a known answer that could not be MEASURED (id match or side tables down) is now an outage (exit 1), not a
  recovery-test halt. The 13:49 halt was that case (dr3_neighbourhood and ap_xp unreachable); run kept in
  blackholes/dr4_run_attempt3_halt_outage/.
- 15:25 UTC: added a query cache (dayone/query_cache/, one CSV + its ADQL per answer, DR4 queries only) so lookups that
  succeed in one retry are not asked again in the next; DR4 is a frozen release, so the same query gives the same answer.

### 2026-12-02 17:55Z: period pile-up near the data span (diagnostic only, not a gate)
Raised by the narration thread: 6 of the 17 cheap-gate survivors have P = 1790-1902 d, just under the DR4 span (~2005 d). Of all 89,461 heavy orbits (fM > 0.3), 3.1% fall in that window; of the 154 GB1 passes, 3.9% (mostly short-period OrbitalAlternative). Among GB1 passes with P > 1000 d, the 1790-1902 d window holds 6 of about 23. Part of this is selection (a heavy fM at fixed wobble favours long P), but a pile-up just under the span is a known sign of poorly constrained or alias periods. The prereg is frozen, so no new gate. It is reported as a diagnostic next to GB5, whose leave-one-calendar-year-out and time-shuffle tests are the relevant checks. Periods within 15% of the span are also flagged "P near span" in the write-up.

### 2026-12-02 18:05Z: DR4 bulk files as a third source (TAP outage workaround)
Both TAP mirrors kept failing (ESA 429 / timeouts, Heidelberg resets / 400 on ap_xp). Following a tip from the hourly thread, dayone/bulk_dr4.py answers the runner's own gaiadr4 queries from the DR4 bulk parquet files (cdn.gea.esac.esa.int/Gaia/gdr4/; region = base pixel char + base-4 digits of level-12 HEALPix of source_id>>35; HTTP range reads of only the row groups whose source_id min/max can hold the wanted stars). It understands only two shapes: `source_id IN (...)` column lookups, and the GB6 2" neighbour cone. The cone reads every level-12 pixel touching a circle 1.5x the radius. Anything else falls back to TAP. It is enabled with DR4_BULK=1 in query_any (dayone_bh.py). Results go to the same query cache, with a `.source` sidecar saying "DR4 bulk parquet".
Check before use: bulk answers for the 3 queries that TAP had already answered and cached (all_source_astrometry, all_source_photometry, all_source_rvs; 40 stars each) agree row for row: 120/120 rows, 0 value mismatches. A cone around 6905816175086865792 finds the star itself. Gates, thresholds and the frozen prereg are unchanged. bh_two_body_orbit is not in the bulk tree, so the novelty label for it still needs TAP (QUERY_ROUNDS=2; unmeasured is allowed for a label).

### 2026-12-02 18:20Z: first pass done; GB5 DataLink fix
First pass finished at 18:02Z using the bulk files (REPORT.md in blackholes/dr4_run/). Recovery test passed. 10 new Weak candidates and 1 Unconfirmed signal. The bh_two_body_orbit novelty label is unmeasured (TAP only).
GB5 first try: all 14 unmeasured with HTTP 500, because ESA DataLink rejects DATA_STRUCTURE=INDIVIDUAL ("deprecated - use DATAMODEL_STANDARD"). Fixed in dayone_bh.py (backup .pre-gb5fix-20261202). Released DR4 epoch astrometry also differs from the draft model in two ways. scan_pos_angle is now a per-CCD array (spread ~1e-3 deg), so the parser takes its mean. Masked integer cells crashed np.ma.filled(nan), so masked ints become float NaN and masked booleans become False. The frozen bh_gb5.py is unchanged. On BH1, 64 usable transits parse, with times 2015-2019.

### 2026-12-02 18:55Z: GB5 (frozen v1) fails the known black holes on real DR4 data
GB5 measured 12 of 14 stars (2 lost to DataLink disconnects: 2898663433685425024, 5599968713481553664). Known answers under the frozen GB5 rules: BH1 fM_lo2s 2.76 (<3, fail), BH2 3.32 but jackknife min 2.82 (fail), BH3 0.0 (P 4194 +- 5759 d, fail). The shuffle test passes everywhere (dchi2 430-1614 vs shuffle max 223-346).
Cause: bh_gb5.transits_from_epoch_astrometry adds agis_source_excess_noise to every transit's error. In DR4 that is the single-star AGIS excess noise, which the orbit itself inflates (BH1 1.13 mas, BH2 1.95, BH3 6.58, against per-CCD errors of about 0.08-0.13 mas). Orbit-fit chi2 is 0.02-8 for 60-150 transits, so the errors are overstated many times over, and the fM lower bounds collapse.
Status: GB5 v1 cannot be trusted on DR4 (it fails the must-pass stars), so every GB5 result is recorded as unmeasured (calibration failed), not pass or fail. No lead changes tier. A fix needs a prereg addendum, which is Derek's call (asked 2 Dec): fit the jitter with the orbit instead of using the AGIS value, accept only if BH1-3 pass and the 300-orbit control stays within the prereg false-pass limit, then rerun the leads.

### 2026-12-02 19:30Z: novelty check: all 11 leads are Gaia team black holes
bh_two_body_orbit was found in the bulk tree under Performance_verification/BhTwoBodyOrbit (not Non-single_stars). All 11 leads are confidence-1 entries there (Gaia-BH7 to BH26), so none is new and all are labelled Known system. Recall: 14 of the 26 confidence-1 stars pass our cheap gates. Details: blackholes/dr4_run/NOVELTY_vs_DPAC.md. GB5 v1.1 lead refits (provisional): 8 pass, 3 fail (BH15, BH23, BH24).

### 2026-12-02 20:05Z: orbit table from bulk files; bulk reader extended
- TAP is still down, so all 1,788 NssTwoBodyOrbit bulk parquet files (2.5 GB, md5 checked) are on local session disk.
- dayone/bulk_orbits.py applies the same row conditions as the TAP queries and the same Campbell conversion.
- Check on the heavy end (fM > 0.3): 1,511 Thiele-Innes + 87,950 Campbell rows. Same counts by type as TAP, and the same 89,461 stars. Elements identical (max relative difference 3e-11). Monte Carlo element errors differ by ~1.5% (median), because conversion runs in parallel chunks with different random streams.
- Light end for Searches 5-6: fM between 0 and 0.02. TAP had no lower bound on the Thiele-Innes rows; dropping fM = 0 removes only a0 = 0 rows.
- bulk_dr4.py now also answers "col AS alias" and "SELECT *" lookups, and dr3_neighbourhood by dr3_source_id (44/44 rows identical to cached TAP). New table mappings: nss_masses, bh_two_body_orbit and gaia_exoplanet_candidates (both under Performance_verification). Sparse tables with no file for a sky region return no rows.
- Gaia team's own exoplanet list: Performance_verification/GaiaExoplanetCandidates (9,595 rows, 9,581 stars; ids Gaia-ASOI-NNNNN; origins ExoProba / LowmassProba / PDark / Gaia DR4 / M2Upper; includes 1,309 "planetary transit" entries). Copy: data/GaiaExoplanetCandidates.parquet. This is the novelty list for Searches 1, 5 and 6, alongside nss_masses. A star on it is labelled "in Gaia team list", whatever its comments field says (e.g. SPURIOUS, SB1).

### 2026-12-02 20:25Z: Search 3: the 4 unmeasured companion stars measured from bulk files
Trinity: acceleration confirmed (JerkColour, significance 11). TIC 53820968: no orbit or acceleration confirmed. TIC 193980106: planet-like confirmed (flat RVs, chi2 p 0.86). TIC 66692069: missed (no orbit solution, though RVs vary by 62 km/s). Details in companion_predictions.md. The Trinity result contradicts the Zenodo thread's wave-2 "failed: single-star fit", which likely missed nss_acceleration_astro during the outage. That thread has been told.

### 2026-12-02 21:05Z: Searches 5-6 first pass
- First try was OOM-killed at 21:02Z (14 GB; unbounded ParquetFile cache in bulk_dr4.py, now bounded at 48). It was restarted and resumes from the query cache. Star look-ups for 866,503 cheap-gate passes run in 1000-id chunks at ~0.3 chunks/s.
- 21:35Z: all_source_rvs side table came back unmeasured: released DR4 calls radial_velocity 'radial_velocity_single' (and _error). SIDE now selects 'radial_velocity_single AS radial_velocity' (backup .pre-rvfix-20261202). Restarted; finished chunks come from the cache.
- 23:48Z: container restarted and killed the 23:20Z run; relaunched.
- 00:20Z (3 Dec): two container restarts (~23:45Z, ~00:00Z) killed the run during the 4-process tier step; likely memory (copy-on-write of the ~4 GB parent in 4 forks). Now 2 processes, workers recycled, 64 parts checkpointed to local disk (TT_CKPT), console on local disk and copied at the end.

## 3 Dec 2026 ~02:05Z — Searches 5-6: neighbour-cone ordering change (no threshold change)
- The full run started 2" neighbour cones for all 162,709 not-ruled-out stars, one bulk query each, writing a cache file per star to the shared mount (15k files after ~1 h). Infeasible; killed at 01:43Z.
- Change in ORDER only: first pass runs with --no-cones (W5 neighbour check = unmeasured for everyone, which never counts as a pass), then cones are computed for a shortlist of non-ruled-out stars and the table is re-tiered with --neighbours. Every gate and threshold is unchanged.
- Tier checkpoints are now keyed by a hash of the neighbour answers (nb0 = none), and Monte Carlo mass draws persist per part, so the re-tier reuses the masses.
- The first --no-cones run failed writing tiers_all.csv (524 MB) to the mount: Errno 27 File too large. Big outputs now go to local scratch; only summaries go to wobble/dr4_run/.

## 3 Dec 2026 ~02:40Z — Searches 5-6 first pass (no cones): results and two code-vs-plan fixes
- First pass done (local scratch, wob_out/). 1,292,393 orbits -> 866,503 pass cheap gates. Per search, best per star: gp 117,608 Unconfirmed / 898 Ruled out / 698,213 Outside; bd 148,650 / 27,195 / 640,874. Nothing above Unconfirmed because W5 (neighbours) was unmeasured for all.
- 234,416 of the Unconfirmed have no host mass by design (FLAME evolstage > 420 = evolved star; the frozen W1 rule gives giants no mass), so they can never rise. Shortlist for cones = W0, W1, W1b, W2, W3 all pass and only W5 unmeasured: 10,318 stars (gp 1,764 rows, bd 10,724 rows). Cones run only for these (nb_shortlist.py -> frozen dayone_bh.neighbours, bulk route, local query cache).
- Recovery: 30 of 31 known answers as expected. Gaia-5 b (DR3 2074815898041643520 = same DR4 id, dr3_neighbourhood probable match) came out "absent": checked by hand, DR4 has NO two-body orbit and NO acceleration solution for it (single-star fit, excess noise 0.34 mas, gof 52). The Gaia team's own DR4 exoplanet list carries it only with origin "Gaia DR3".
- The code marked a must-keep with no DR4 orbit as a failure, but the frozen rule (wobble/known_answers_v1.yaml) judges only must-keeps that HAVE a DR4 orbit, and makes the test unmeasured if fewer than half have one. Code fixed to match the written rule (backup dayone_wobble.py.pre-recoveryfix-20261203); the "half" check is now enforced too (bd: 6 of 7 have orbits; gp: 2 of 2). Not a loosening: it implements the frozen text. Gaia-5 b's missing DR4 orbit is itself reported.
- Novelty labels (never gates) are now computed only for Weak candidate or better when NOVELTY_WEAK_UP=1 (the 266k Unconfirmed would need ~75 min of DR3-id look-ups for labels nobody acts on). Unconfirmed rows in the report show "not checked" for known_host.
- ~03:50Z: first shortlist cone pass gave 6,670 of 10,318 "unmeasured". Cause: dayone_bh.neighbours loops with DataFrame.iterrows, which upcasts an all-numeric row to float64 and corrupts 19-digit source_ids, so the cone never "finds the star itself" (answer void -> unmeasured; fail-closed, no false passes). My driver passed numeric-only columns (source_id, ra, dec, G); the frozen runs passed a string column too (object dtype keeps ints), which is why Search 4's 40 cones were all measured (checked: extra.csv 39 False / 1 True). Fixed with to_dict('records') (backup dayone_bh.py.pre-idfix-20261203); bad file kept as wob_out/neighbours_shortlist_BADIDS.csv; cones re-run (cached).

## 3 Dec 2026 ~04:45Z — Searches 5-6 STOPPED at the recovery test (frozen rule)
- Re-tier with shortlist neighbour answers: HD 68638 A b (must-keep brown dwarf) Ruled out at W5. All other 30 known answers right (Gaia-5 b has no DR4 orbit, not judged).
- Cause: DR4 all_source_astrometry includes non-catalogue sources (in_gaia_source False) around bright stars; HD 68638 A's 5 "bright neighbours" are all of that kind. 179 of 306 W5 failures are this; 127 are real catalogue neighbours.
- As frozen: stopped, nothing loosened, no candidates announced. Draft fix wobble/prereg_wobble_v1_w5_addendum_DRAFT.md (count in_gaia_source = True only) awaits Derek.
- Counts before stop (best per star, both searches): Weak candidate gp 1,120 / bd 8,622 (known answers included, novelty not done). Not reportable while the recovery test fails.
- The run process was ended by the 2 h background limit during novelty labels; tiers.csv/recovery.csv were already written (local scratch).
- ~05:10Z PREP ONLY (not applied): neighbour answers under draft W5 v1.1 computed from the cached cones -> scratch wob_out/neighbours_shortlist_v11_DRAFT.csv: 10,190 no neighbour / 127 real catalogue neighbour (HD 68638 A b: no neighbour). The 272 earlier "unmeasured" came from non-catalogue sources with no G. Rerun waits for Derek's answer on the card.
- 05:09Z Derek approved W5 v1.1 ("Yes, fix and rerun"). Addendum wobble/prereg_wobble_v1_w5_addendum.md, code scripts/w5_v11_neighbours.py, answers wobble/dr4_run/neighbours_shortlist_v11.csv; hashes in wobble/HASHES.txt. Rerun started (re-tier with v1.1 answers, then novelty for Weak+).

## 3 Dec 2026 06:44Z — Searches 5-6 first pass DONE under W5 v1.1 (recovery test PASSED)
- Recovery: all 30 known answers with a DR4 orbit right (HD 68638 A b back to Weak candidate); Gaia-5 b no DR4 orbit.
- Weak candidate (ceiling until W6 refit): planet range 1,215, brown-dwarf range 8,963 (known answers excluded).
- Novelty vs the Gaia team's exoplanet list (data/GaiaExoplanetCandidates.parquet): planet range 1,182 on it, 33 not (none known in NASA archive). Brown-dwarf range 1,374 on it, 7,589 not (median 61 MJ, i.e. mostly near the star boundary).
- The 33: Gaia's own nss_masses gives low exoplanet probabilities (mostly 0.001-0.07) where present -> they lean "stellar companion"; our W3 passed them. Many periods 1,300-2,000 d, close to the 66-month DR4 baseline (weakly pinned). List: wobble/dr4_run/planet_range_not_on_gaia_list.csv. Note: the runner's 20 ALERT lines did not use the Gaia list (3 of 20 are on it).
- Next: W6 own refit (epoch astrometry) + W4 for the 33, then the nearest brown-dwarf-range ones; verdicts to vd.Run.
- Removed stale big CSVs from wobble/dr4_run (orbits/scored/side, ~1 GB, from the killed 2 Dec run; regenerable from bulk files with bulk_orbits.py + dayone_wobble.py) to respect the 10 GB project cap.

## 3 Dec 2026 06:55Z — W6 v1.1 approved by Derek (same noise fix as GB5 v1.1). Addendum wobble/prereg_wobble_v1_w6_addendum.md; known answers refit first.
- 07:30Z W6 v1.1 acceptance (known answers): GJ 876 b, BD-17 63 b, HD 68638 A b, HD 91669 b, BD-00 4475 b, HIP 105707 b all PASS (period within 0.1-1.4 sigma of DPAC, shuffle null beaten, mass in range, jackknife holds; jitter 0.03-0.15 mas). DENIS J0823 b: refit holds (P 248.0 vs 248.3, dchi2 438 vs shuffle max 189) but W6 is UNMEASURED because its host (L dwarf) has no mass, same reason W1 is unmeasured for it. TYC 4998-437-1 b: DataLink dropped the connection -> retrying. Data wobble/dr4_run/w6v11_known.jsonl.
- Leads (the 33) refit now as PROVISIONAL; whether DENIS-unmeasured satisfies acceptance 1 goes to Derek.
- 07:48Z Derek: DENIS J0823 b's W6 (refit holds, mass unmeasured for lack of host mass) counts toward acceptance 1 ('Yes, count it'). Acceptance 1 then hinges on TYC 4998-437-1 b (retry running first in the leads batch).
- 07:50Z TYC 4998-437-1 b W6 v1.1 PASS (P 558.6 vs 557.8, 0.2 sigma; shuffle beaten; 39.4 MJ; jackknife holds). Acceptance 1 MET. Leads' W6 now count, but no lead is Vetted until the 100-single-star control is run under v1.1 (acceptance 2).
- 07:49Z Derek: run the 100-star W6 control ONLY if at least one of the 33 passes W6 (otherwise skip).
- ~08:30Z W6 v1.1 on the 33 (planet range, not on Gaia team list): 23 pass, 7 fail (period disagrees or mass leaves range), 3 unmeasured (DataLink). 22 of the 23 also pass W4 -> could reach Vetted once the control is run. Table wobble/dr4_run/planet_range_33_w6v11.csv. Caveat: several pass with P near/over the 66-month baseline.
- Control sample (Derek: run since a lead earned it): TAP down, so drawn from DR4 bulk files (scripts/w6_control_pick_bulk.py): 40 random astrometry files x 1 random row group (seed 20261202), same cuts as frozen cmd_control_ids (RUWE<1.4, parallax>5, in_gaia_source, not in fM<0.02 orbit table, G 9.9-16.6) -> pool 120, 100 drawn (wobble/dr4_run/control_ids_w6v11.csv). Sampling route differs from the TAP TOP-2000 query; cuts identical.
- ~09:45Z ESA DataLink returning HTTP 500 / timeouts: lead retries and the control are waiting; re-check scheduled hourly.
- ~10:15Z Data-source rule (Derek, 3 Dec): ESA DataLink down (500/timeouts); ARI TAP unreachable; MAST has no DR4 epoch astrometry (gaiadr3 only). FOUND: DR4 bulk copy of epoch astrometry at Gaia/gdr4/Golden_sample/EpochAstrometryGoldenSample (12,435 Parquet files, 3.5 TB, region-partitioned like the rest; range reads ~1-3 s/star). Check: HD 68638 A, bulk rows -> bh_gb5.transits_from_epoch_astrometry IDENTICAL to the DataLink VOTable (121 transits, max diff 0). dayone_bh.fetch_epoch_astrometry now falls back to it (DR4_BULK=1) or uses it first (EPOCH_BULK_FIRST=1); backup dayone_bh.py.pre-epochbulk-20261203. Source used for the 3 lead retries and the 100-star control: DR4 bulk epoch astrometry.
- 10:23Z the 3 retried leads (bulk epoch astrometry) all PASS W6 v1.1 -> 26 pass / 7 fail of the 33. Control (100 stars, bulk epoch astrometry) started 10:23Z, ~4 h.
- 12:30Z: the bulk 'golden sample' epoch astrometry is NOT complete: 21 of the first 61 control stars have no rows there (DataLink still down) -> unmeasured. Control coverage may be biased toward whatever the golden sample selects; to be noted with the summary.

## 3 Dec 2026 13:56Z — W6 v1.1 control done; 25 planet-range stars pass W0-W6
- Control summary (wobble/dr4_run/W6_CONTROL.md): 7 of 72 measured single stars beat all 200 shuffles (9.7%, Wilson 4.8-18.7%); 28 unmeasured (no rows in the bulk "golden sample", DataLink down). Of the 7, ~2 also hold the jackknife; the controls have no DPAC period, so W6's period-agreement part can't be tested on them. Reading: the shuffle part alone is a weak filter (~1 in 10 single stars pass); the period agreement with DPAC does most of the work.
- 25 of the 33 planet-range stars not on the Gaia team list pass W0-W6 (planet_range_pass_W0_W6.csv). Control summary exists.
- Expensive checks (prereg): SIMBAD down (CDS 404 page) -> literature unmeasured; ADS full-text search by source_id: 24/25 zero hits, 1 only in the CARMENES M-dwarf input catalogue (3232591299792476672). XP single-star fit and archival imaging NOT run; transit-window labels NOT run. So they stay "Weak candidate (W0-W6 pass, expensive checks pending)"; none called Vetted yet.

## 3 Dec 2026 15:20Z — expensive checks on the 25 (Derek: "Yes")
- Transit windows (label; dayone_wobble.py transits with TRANSIT_IDS filter, lccache from diplo 0.5.0 installed --no-deps): 16 measured, chance of transit 0-3.2% per conjunction, 0 usable TESS windows (all too wide or <1%); 9 unmeasured (OrbitalAlternative solutions lack t_periastron). wobble/dr4_run/planet_range_25_transits.csv.
- Close companions from DR4 itself (NssResolvedPair / NssMultiplicity / OpticalPair via bulk): 3 of 25 have a bound resolved companion star just outside W5's 2" radius:
  1581821822164588416 (2.78", dG 2.6, ResolvedPairLinear), 6176833914259261568 (2.25", dG 2.5, ResolvedPairACCELERATION), 6837602198819215488 (2.58", dG 3.8). No threshold for this exists in the prereg; flagged, not counted as a pass. For 6176833914259261568 (the nearest, P ~ the full baseline) the curved motion of the wide pair is a plausible non-planet explanation.
- XP single-star fit: no code exists yet; not run. SIMBAD still down.

## 3 Dec 2026 ~16:00Z — X1 red-excess check: calibration FAILED -> unmeasured (as pre-registered)
- Method wobble/prereg_wobble_v1_xp_check.md (hashed 15:20Z before results); code scripts/wobble_xp_check.py; data wobble/dr4_run/xp_check_X1.csv. Inputs: DR4 ap_xp absmag_ks_gspphot/aks_gspphot (bulk) + 2MASS PSC Ks (IRSA TAP).
- Reference: 90 control stars, centre -0.188 mag, sigma 0.065, cut 0.194. Known hosts: 4 of 8 FAIL (HD 68638 A, GJ 876, HD 91669, DENIS J0823; excess +0.02 to +0.10 vs control centre -0.19) -> by the rule X1 is unmeasured for every lead. Not re-tuned (would tune on the answer key). Likely cause: GSP-Phot's Ks prediction has an offset that depends on distance/type; the faint, distant control stars aren't like the nearby bright hosts.
- Raw lead excesses (for the record, not judged): -1.03 to +0.06; 22 measured, 3 NaN. They sit in the same range as the known planet hosts.
- Outcome: all 25 stay Weak candidate (W0-W6 pass; X1 unmeasured; 3 flagged for a resolved companion; literature partial). No Vetted.

## 3 Dec 2026 ~18:20Z — Search 1 started (Derek: "Do it")
- Stage GA0 only, tier 1 = 57,165 TESS-CVZ stars (search1_tier1/). Light curves: DR4 bulk Photometry/EpochPhotometry (7.1 TB, range reads; DataLink not needed). Runner scripts/s1_ga0_run.py: gaiats.prepare + gaiats.search (unchanged, P 0.4-20 d) on the real AND flux-inverted light curve of every star, same steps for both. Output search1_dr4/ga0.jsonl (resumable).
- Duration grid needs star density: from abs_g via wobble_gates MG/mass table, R = M^0.8 (default 1.4 g/cc outside the table). Grid choice only, not a gate.
- No DR3 has_epoch_photometry filter (that flag is DR3; DR4 has epoch photometry for all).
- Cost: search ~3.3 s per light curve -> ~27 h on 4 cores. GA0 cutoff will be set from the inverted run's SNR distribution, then GA0b-GA8 on survivors.
- 3 Dec 23:35Z: container restarted; the first S1 launch had written NOTHING in 5 h (chunk-wide source_id range read nearly every row group of 24 x 220 MB files per 200-star chunk). Fixed: per-star ranges for row-group skipping + filt_vals mask. Restarted 23:37Z.

## 3 Dec 2026 23:50Z — SIMBAD literature check of the 25 (Harvard mirror; CDS main site 404)
- File wobble/dr4_run/planet_range_25_simbad.csv. 20 of 25 in SIMBAD; none listed as planet host or with a companion paper on the wobble.
- 6176833914259261568 = HD 121271A = GJ 1181 A, a known visual binary (WDS J13550-2905, RST 1755), in an astrometric mass-ratio study of resolved binaries (2021AJ....162..260). Combined with DR4's ResolvedPairAcceleration at 2.25": the wobble is most simply the binary. Downgrade per Derek's rule (Unconfirmed signal at most).
- 2972995260148572160 = HD 31956B: component of a pair (flagged).
- 3232591299792476672 = G 82-48 = GJ 3313: in the public HARPS RV database (Trifonov et al. 2020, A&A 636, A74) -> free archival RVs exist; possible decisive check.
- HD 72936, HIP 51249 (LP 490-23), HD 94189: in Kervella et al. 2019 (Gaia DR2 proper-motion anomaly) - consistent with an unseen companion, says nothing about its mass class.

## 2026-12-04 04:40Z GJ 3313 (DR4 3232591299792476672) HARPS RV check (Derek "1&2", #2)
- Source: Trifonov+2020 HARPS RVBank via VizieR Harvard mirror (CDS ftp 404). Saved wobble/dr4_run/gj3313_harps_rvbank.tsv.
- Only 6 HARPS RVs, 6 nights in Oct 2007 (BJD 2454397.9-2454403.8). rms 3.3 m/s, slope ~-0.3 +- 0.6 m/s/day, single-lined CCF (FWHM 3.27 km/s steady).
- DR4 orbit predicts K = 157 m/s (a0 0.804 mas, i 53 deg, e 0.75, P 1755 d) but only ~0.3 m/s change across those 6 nights (orbital phase 0.90). Test cannot tell planet from star: UNMEASURED (not a pass). No visible second star in the spectrum is weak evidence only.
- Tier unchanged: Weak candidate. Real test needs new RVs (one or two epochs, K~157 m/s is easy for HARPS/ESPRESSO-class).
- 2026-12-04 12:16Z: Search 1 GA0 found dead with no saved output (container restarted; log stopped 00:00Z after 4/298 regions). Restarted from scratch.
- 2026-12-04 14:40Z: Search 1 GA0 moved to GitHub Actions (cloud machine shuts down when idle): TT PR #407, workflow gaia-dr4-s1.yml, 16 pieces, artifacts ga0-NN.jsonl. Start it from the Actions tab once merged.

## 2026-12-04 19:10Z Search 1 GA0 complete (GitHub Actions run 47357282394, TT PR #407)
- Output: search1_dr4/gha/ga0-00..15.jsonl (16 pieces). 57,165 stars: 55,030 measured, 2,135 unmeasured (almost all "0 points": no DR4 epoch photometry in bulk).
- Null cutoff (frozen rule: max upside-down SNR over the same sample) = 1300.1. Real stars above it: 1 (2265611402014658944, SNR 1453, P 1.303 d, n_in 3, depth 3.35 = nonsense, no TIC) -> fails GA0 ">=4 in-transit points". GA0 survivors: 0.
- Real vs upside-down counts above SNR 10/20/50/100/300 logged in thread; the two runs look alike, so the strong "dips" are outliers/variability, not transits.
- Reading: no candidate, but a WEAK negative: the cutoff is so high that only absurd signals could pass; known-answer recovery on this sample was not run (unmeasured). Suggested test improvement (needs addendum + Derek): clean single-point outliers identically in real and flipped curves before the search, then re-derive the cutoff; plus run the known-answer recovery (DR4 transit list / hot Jupiters) on the same pipeline.

## 2026-12-05 Search 1 v2 (GA0 rerun, cleaned + planted transits) complete (TT PR #461, run 47506337366)
- Addendum prereg_s1_v2_addendum.yaml (sha256 e670858e...f1047) written before the run. Data: ESA DR4 bulk files. Output: search1_dr4/v2/ (ga0v2-*.jsonl, inject-*.jsonl, summary.json/txt).
- v2 cutoff (highest upside-down SNR, 10-sigma two-sided clip before flipping) = 22.7 (v1: 1300.1). 55,030 measured, 2,135 unmeasured (no epoch photometry). Survivors (real SNR > 22.7 and >= 4 in-transit points): 0. Real vs upside-down counts above SNR 6/10/15/20: 25,632/4,140/247/3 real vs 26,424/4,683/447/5 upside-down: no excess of real dips.
- Planted transits (2,318 stars measured of 2,400): found at depth 0.3%: 0/2318; 1%: 13/2318 (0.6%, 95% 0.3-1.0%); 3%: 9/2318 (0.4%, 0.2-0.7%). Among fakes with >= 4 snapshots actually inside: 1%: 13/1074 (1.2%, 0.7-2.1%); 3%: 9/399 (2.3%, 1.2-4.2%). v1 cleaning found 0 at all depths (its 1300 bar). Clip-5 variant found 0 (it throws away the dips).
- Reading: v2 fixes the cutoff but the search is still very insensitive: transits have ~1-2 snapshots inside and the cutoff (22.7) is far above the SNR a few in-dip points give. Negative covers only what the recovery table shows.
