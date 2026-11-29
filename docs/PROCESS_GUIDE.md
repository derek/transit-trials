# Process guide

How this project searches public data for new planets and stars, and how it tries to prove each find wrong. It merges the process notes of every run so far:

| Run | Sample | Notes merged from |
| --- | --- | --- |
| Planet run 1 | 4,028 M dwarfs, 20+ TESS sectors | [case TIC 38699429](../cases/TTC-0007/) |
| Paper run (round 3 on TIC 38699429.01) | 1 star | [`paper/PROCESS_NOTES.md`](../cases/TTC-0007/paper/PROCESS_NOTES.md) |
| Planet run 2 | 3,821 M dwarfs, 10-19 sectors | [`cases/TTC-0016/PROCESS_NOTES.md`](../cases/TTC-0016/PROCESS_NOTES.md) |
| Planet run 3 | 4,557 K dwarfs | [`searches/TTS-0005/PROCESS_NOTES.md`](../searches/TTS-0005/PROCESS_NOTES.md) |
| Single-transit run | 12,820 Sun-like dwarfs | [`cases/TTC-0012/PROCESS_NOTES.md`](../cases/TTC-0012/PROCESS_NOTES.md) |
| Stellar re-test | 6 eclipsing-binary and third-star cases | [`searches/TTS-0002/stellar-retest-2026-11-26/PROCESS_NOTES.md`](../searches/TTS-0002/stellar-retest-2026-11-26/PROCESS_NOTES.md) |
| Circumbinary hunt | 282 eclipsing binaries, southern CVZ | [`searches/TTS-0006/PROCESS_NOTES.md`](../searches/TTS-0006/PROCESS_NOTES.md) |
| Circumbinary search, corrected clock | the same 282 binaries | [`searches/TTS-0028/PROCESS_NOTES.md`](../searches/TTS-0028/PROCESS_NOTES.md) |
| White-dwarf search | 6,045 white dwarfs with 2-min TESS data, G < 17 | [`searches/TTS-0008/PROCESS_NOTES.md`](../searches/TTS-0008/PROCESS_NOTES.md) |
| TOI re-vet | TOI-7871.01, an undecided TESS candidate | [`cases/TTC-0017/PROCESS_NOTES.md`](../cases/TTC-0017/PROCESS_NOTES.md) |
| External claims check | 2 Zenodo planet claims by other researchers (TIC 402710280, TIC 4206066) | [`searches/TTS-0010/PROCESS_NOTES.md`](../searches/TTS-0010/PROCESS_NOTES.md) |
| TTV search | 346 TESS planets and candidates, transit timing | [`searches/TTS-0012/PROCESS_NOTES.md`](../searches/TTS-0012/PROCESS_NOTES.md) |
| Gaia DR4 preparation | 214 known Gaia transit candidates, 871 Gaia orbits | project folder `discovery-gaia-dr4/` |
| Vetting-test study | 2,416 settled TOIs (1,347 planets, 990 false positives) | [`searches/TTS-0011/PROCESS_NOTES.md`](../searches/TTS-0011/PROCESS_NOTES.md) |
| Exocomet + crumbling-planet searches | 8,371 A/F stars (single lopsided dips); 1,795 K dwarfs (changing-depth dips, 0.33-3 d) | [`searches/TTS-0015/PROCESS_NOTES.md`](../searches/TTS-0015/PROCESS_NOTES.md) |
| Hot-subdwarf search | 1,140 known hot subdwarfs with 2-min TESS data, G < 14.5 | [`searches/TTS-0044/PROCESS_NOTES.md`](../searches/TTS-0044/PROCESS_NOTES.md) |
| Referee-style review and NASA full-frame re-check | the two paper drafts; all 22 case stars | the referee review (kept outside the public repo with the drafts), [`reviews/2026-11-27-ffi-detection-recheck.md`](../reviews/2026-11-27-ffi-detection-recheck.md) |
| Gaia warnings as rule-out tests; Pan-STARRS neighbours | settled TOIs (answer key) | [`searches/TTS-0039/REPORT.md`](../searches/TTS-0039/REPORT.md), [`searches/TTS-0043/REPORT.md`](../searches/TTS-0043/REPORT.md), [DATA_SOURCES.md](DATA_SOURCES.md) |
| Gaia DR3 transit candidates | Gaia's 214 `vari_planetary_transit` stars | [`searches/TTS-0041/README.md`](../searches/TTS-0041/README.md) |
| Gaia DR3 low-mass companions | 783 stars with a Gaia wobble companion under 80 Jupiter masses | [`searches/TTS-0042/README.md`](../searches/TTS-0042/README.md) |
| Gaia DR4 black hole companions (pre-registered 28 Nov) | DR3 rehearsal: 1,902 heavy-wobble orbits, 7 known answers | [`docs/gaia_dr4_black_holes/README.md`](gaia_dr4_black_holes/README.md) |
| Gaia DR4 snapshot windows for test N6 (28 Nov) | 24 periodic cases, 3,098 predicted Gaia looks | [`docs/gaia_dr4_n6_windows/README.md`](gaia_dr4_n6_windows/README.md) |
| Heartbeat stars | 210 hot stars near the south ecliptic pole | [`searches/TTS-0046/README.md`](../searches/TTS-0046/README.md) |
| Settle leads | TIC 167304040 (third star), TOI-7900, 7879, 7737, 7673, 7930.02 | [`searches/TTS-0029/PROCESS_NOTES.md`](../searches/TTS-0029/PROCESS_NOTES.md) |
| Hidden third stars, round 2 | 363 detached TESS eclipsing pairs (north ecliptic pole + southern band) | [`searches/TTS-0061/PROCESS_NOTES.md`](../searches/TTS-0061/PROCESS_NOTES.md) |

The detailed notes stay where they are. This page is the version to follow.

---

## The lessons that matter most

1. **Cheap gates first.** Check that a signal isn't already known, and run the seconds-per-star tests, before any test that takes minutes. In run 3, 57 of the 84 strongest signals were already known planets, candidates or SPOC detections.
2. **Make every gate fail once on purpose.** A test that has never gone red may be unable to. Feed each gate a fake input it must reject. This caught real bugs: `min(8, NaN)` in Python returns 8, so a missing value passed a Gaia gate, and `not None` is `True`, so a missing catalogue answer counted as "no match".
3. **Empty input and outages are "unmeasured", never a pass.** No data, no transits, a missing star radius, an archive that is down: the gate says *unmeasured*, and an unmeasured gate can't let a candidate through. SIMBAD going down during the single-transit run was recorded that way.
4. **Set thresholds from a null run, not from habit.** Run the identical search on light curves turned upside down, so dips become bumps and anything "found" is noise. The detection cutoff must sit above the null's maximum. The old cutoff (SDE 9) was far too low: about 850 noise-only stars would clear it in a 4,028-star survey, and the 0.1% false-alarm level is about SDE 26. The search score alone is never enough: on active stars the upside-down flares reached a score of 984.
5. **Make the null fair.** The real search clips upward spikes (flares). Flip the light curve first and then clip both directions the same way, or the flipped flares inflate the null. For single dips, remove asteroid crossings from the null too (see step 5).
6. **Measure the star yourself.** Derive the star's radius from 2MASS Ks and the Gaia parallax (Mann et al. 2015, mass from Mann 2019) instead of trusting the catalogue. Then fit the transit with the stellar density free and compare it with the measured star. Report the impact parameter: a grazing transit (b > 0.9), or a density far from the measured one, is a red flag for a diluted eclipsing binary.
7. **Find the dip's real source in the pixels.** Use a difference image and fit every Gaia star nearby as the possible source. Then state the faint-neighbour limit: the faintest star that could still cause the dip and is not ruled out. Then run the aperture-size test (`tools/transit/aperture.py`): in our own photometry, compare the missing light inside a 1-pixel and a 2.5-pixel circle with a fake dip planted on the target and one pixel away. Quote error bars from transit-free times, never white noise, for any pixel-level number, and skip blank cut-outs as unmeasured.
8. **Cross-match NASA's detections (SPOC TCEs) early, at every period ratio.** Do it before vetting, not at the end. The search often locks on to 4× or 5× the true period, so match every ratio n/m with n, m ≤ 10. Run 3 found that the old list of ratios (½, 2, ⅓, 3) let two known false positives through as "new". **NASA keeps two detection lists.** The bulk TCE lists cover only stars observed at 2-minute cadence. Stars searched in the full-frame images get their own detection report ("Data Validation" product, TESS-SPOC, at MAST), one per star, in no list. The deep stage reads those reports too (`known.ffi_check`, test `known.ffi_tce`, information only). TIC 38699429.01 had such a report (Sectors 56-69, dated September 2024) while our write-up said NASA had not detected it.
9. **Check asteroids for single dips.** An asteroid crossing the background pixels makes a fake dip. Look it up with SkyBoT and use its VOTable output: the text output returns an empty answer both for "no asteroids" and for errors.
10. **Use more than one vetter.** LEO-Vetter caught empty data, unequal odd/even eclipses and secondary eclipses. It missed an injected V-shaped eclipse and a large diluted eclipse; only our own shape test caught those. Keep both.
11. **Watch Gaia ID versions.** The TIC lists Gaia **DR2** ids. Usually the DR3 id is the same number, but not always (TIC 193980106). Use `lc.gaia_for_tic()`. Gaia **DR4** (from 2 Dec 2026) renumbers some stars again: use `lc.gaia_dr4_for_tic()`, which goes through DR4's `dr3_neighbourhood` table and flags split or unclear matches as `ambiguous` (record those `unmeasured`); never reuse the DR3 number ([gaia_dr4_release_day.md](gaia_dr4_release_day.md)).
12. **Gaia alone can't find periods.** On Gaia's sparse sampling the right period was the top peak for only 7% of known hot Jupiters. Use Gaia to find stars that dip, and get the period from TESS (or ZTF).
13. **Recompute every headline number from raw output.** Never copy from a summary. List the source file next to each number (`numbers.md`). Run 3 caught itself: two numbers read off a table by eye (45 of 69, 0.83) came out as 43 of 69 and 0.87 when re-derived.
14. **A companion star stretches its host into an egg shape.** A star or brown dwarf in a close orbit pulls its host slightly out of round, so the brightness wobbles twice per orbit. The size of that wobble sets an upper limit on the companion's mass: roughly 1.2 × (companion mass / star mass) × (star radius / orbit size)³, about 1,000 ppm for a 0.08-solar-mass companion on TOI-7871.01's orbit, and about 13 ppm per Jupiter mass. Measure it on light curves that were **not** smoothed first (smoothing erases a wiggle that slow), with the transits masked. It only tests companions of the target itself; a blended pair elsewhere passes.
15. **For white dwarfs, the eclipse length tells planet from star.** A white dwarf is Earth-sized, so a planet crosses it in minutes: a Jupiter-sized body at an 8-hour orbit takes about 10 minutes. A 20-minute eclipse needs a body about 0.2 solar radii across (a small star), and 40+ minutes or a second eclipse means a normal star, usually a neighbour.
16. **Watch the crowding number.** When the target supplies only a small share of the light in its pixels (the `CROWDSAP` header value; 3-15% in all four blended white-dwarf cases), the pipeline divides by it, so a 1% dip on a neighbour looks like a 10-40% dip on the target.
17. **Circumbinary planets need predicted transit times.** Around an eclipsing pair, the planet's transits shift in time and depth from orbit to orbit, so a search for free single dips is weak. Our hunt found the known planet TOI-1338 b but scored it 23.7 against a cutoff of 24.1, and recovered only 21% of injected 3,500-5,000 ppm dips. A search that predicts the dip times from the binary's orbit is needed. **Done (2026-11-27):** `tools/transit/circumbinary.py` searches on a clock corrected for the star's swing and recovers TOI-1338 b at 30.3 against a cutoff of 19.38 ([report](../searches/TTS-0028/REPORT.md)).
18. **Match positions at the right epoch.** TESS target lists give positions mostly at the Gaia epoch (2015.5/2016), not J2000. Matching only J2000 lost fast-moving white dwarfs, including the known planet host WD 1856+534 (4.2" off). Match both epochs.
19. **Score every test on settled candidates before trusting it.** NASA's settled TOIs (confirmed/known planets vs false positives) are a free answer key. Split by star, set cutoffs on one half, score the other half once, and write the rules down first. Our full established gate set fails 55-57% of real TOI planets there; the single-event gate fails every 3-transit signal by arithmetic (each transit carries 33% > 30%).
20. **Ask Gaia about the neighbours and the velocity.** Two cheap Gaia gates catch false positives that every light-curve and SPOC test missed: a Gaia DR3 eclipsing binary within 2' at the same period (0 of 1,347 planets failed), and Gaia RV epoch scatter above 8.4 km/s (1.7% of planets failed). See step 5.
21. **Fakes must look like the real thing before they can calibrate anything.** In the timing search the first fakes returned far fewer transits and 3× larger timing errors than the real planet: one bug turned the whole fake light curve into NaN, another fitted the fake's transit shape to data without the fake in it. Compare fake and real transit counts and error bars before trusting a null. And since fakes share the real time stamps, they cannot reveal a clock error: check that across stars instead (average the timing residuals of quiet planets per sector).
22. **Look up every citation before writing it.** Two literature references typed from memory into the verdicts table were wrong; ADS caught them.
23. **Flipped flares look exactly like comets.** Upside down, a flare's sudden rise and slow fade is the comet template (sharp start, slow recovery). In the exocomet search a flipped flare set the noise bar (52 instead of about 28). Any lopsided-dip search needs a flare test that works the same in both orientations.
24. **Mask flares, broken sectors and zero-scatter sectors in both runs.** In the crumbling-planet search, flares (found in the original orientation), sectors whose flux jumps by more than 20%, and sectors whose residual scatter came out as 0 (a running median returns the central value on smooth stretches) gave single stars upside-down scores up to 5 million. Remove them identically in the real and upside-down runs before setting a cutoff.
25. **Keep "no single event dominates" in every repeating-dip search**, even one built to allow changing depths: all 13 stars that passed the other crumbling-planet gates were one deep event folded at many periods.
26. **Pulsating A/F stars need their pulsations fitted together with the dip.** Removing pulsations first left enough noise that 0 of 400 fake comet dips cleared the bar, and Beta Pic's real comet scores 11 in our detector.
27. **Validation may only get better.** Every pull request is scored on a fixed scorecard (`tools/scorecard.py`): known TOIs kept, planted fake planets found, false alarms on upside-down light curves, and the settled-TOI answer key. Any number worse than the frozen baseline (`tests/scorecard_baseline.json`) blocks the merge; the baseline only moves up. Changes to search, measurement or gate code (a "testing-flow" PR) also run the slow real-star tier before the PR is opened and paste a before/after table in it (AGENTS.md). A trade-off (one number better, another worse) needs Derek's go-ahead.
28. **Detrend around a signal before measuring it.** A running-median baseline sags under a deep transit, so the dip looked shallower and the flatness test saw bumps around every transit: on stars with many sectors it rejected 43 of 49 strong short-period fake planets. Vetting now re-detrends with the signal's transits bridged over (planted fakes passing every gate: 36 to 41 of 60).
29. **A score that adds seasons up separately is not a substitute for folding all the data together.** Each season contributes its own best noise bump, while a real dip gets no credit for lining up across seasons. TOI-7709.01 (signal-to-noise 12 in our own data) scored 4 that way and 16.5 with all data folded together. Run the all-data score over the whole period range, and when only part of the stored null is affected by a change, re-search just the stars whose prepared light curve changed (`run_null.py --reuse`) and re-vet all of them.
30. **One light curve can hold more than one spinning star, and a cleaner signal-to-noise is not the same as a cleaner search.** TOI-2267 is two red dwarfs in one pixel with spot wobbles of 0.70 and 0.49 days; removing only the stronger one left the planets at 9-13 times the noise but still hidden, because the leftover wobble filled the period spectrum with bumps. Remove each dominant spot pattern in turn, and on stars spotted most of the time smooth with a shorter window, but only where that window is at most half a spin (on faster spinners it cost planted planets and gained nothing). Check any such change with fake planets planted on real spotted stars, not only on the star that prompted it: here the gain was 2 planets in 39 ([report](../searches/TTS-0027/README.md)).
31. **A spotted star echoes at whole multiples of its spin.** It repeats its brightness pattern every turn, so folding the light curve at 3, 7, 11 or 13 spins stacks the spot dimming like a transit. The hourly runs found such echoes at 4 to 19 times the spin, all within 0.01% of the exact multiple, and until 27 Nov only the flatness gate caught them. Gate G1_echo (`periodic_gates_v6`) now rejects a signal at 3-25 times, or a third or quarter of, a clear spin to within 0.05%; by chance it costs a real planet about 0.2-0.5% of the time. Measure the spin with the candidate's own dips cut out: otherwise a sub-day planet's dips are taken for the spin, all 13 planted sub-day planets that the old spin test rejected were such cases, and on the scorecard 9 more of 60 planted planets now pass every gate (42 to 51) ([report](../searches/TTS-0036/README.md)).
32. **A sensitivity test must show that something moved.** "We changed the assumption and the answer stayed the same" only counts if the fit was free to move. In the triple-star model of TIC 300560295, the runs with the stellar prior removed and doubled returned the starting numbers to ten digits: the fit had been restarted at its own best point and never left it. Start such a test away from the best fit (or re-sample), report how far each number moved, and treat a result identical to the start as *not measured* (found by the referee-style review of 27 Nov).
33. **A hold-out test starts from scratch.** A "fit the early data, predict the late data" test is only a prediction if nothing about the early fit came from the late data. That includes the starting point: the TIC 300560295 hold-out fit was started from the answer fitted to all the data, in a problem where only 3 of 11 random starts find that answer. Run the whole search again on the early data alone, and report the forecast's average miss as well as its scatter (same review).
34. **Report every comparison, and give the spread between methods.** If five numbers are compared with outside data, all five go in the write-up with both uncertainties, the misses in the main text (a draft write-up of the triple star showed three Gaia matches and left out a miss of about three error bars). And when a measurement depends on how it is made, quote that spread next to the statistical error: the dip of TIC 38699429.01 is 2.4% to 2.9% deep depending on the photometry, so its size is 2.7 to 3.1 Earth radii, not 3.07 ± 0.14 (same review).
35. **Search the literature, not just the lists, before calling a find new.** The TOI, CTOI and TCE lists only hold what NASA and ExoFOP track, and every novelty miss so far slipped past them. The 10.29-day dips of TIC 300560295 had been listed three times, in a 2020 paper, on ExoFOP's community list (2019) and in the DTARPS-S survey ([TTC-0006](../cases/TTC-0006/REPORT.md)); two of the four "new" eclipsing binaries of 24 Nov were in the IJspeert catalogues; a known HW Vir binary was missed because only two tables of a paper were read (step 8b). Before a case first calls anything new, search ADS full text for the bare TIC number and every other name of the star (HD, Gaia, 2MASS, ...; `full:"300560295"`, token `ADS_API_TOKEN`), look at SIMBAD's reference list, search VizieR by position across all catalogues, and check VSX (`lc.vsx_cone`). Write down what was searched and when. A match with a checkable bibcode, DOI or arXiv id counts; "nothing found", or a search that did not complete, is *unmeasured* and is not evidence that the find is new. The scripted look-up `python3 tools/literature.py <TIC> --case cases/TTC-NNNN --out cases/TTC-NNNN/literature` runs all of these and lists what the case page already cites, what it found that the page lacks, and what it missed (information only, test `novelty.literature`; first run on Carousel, 28 Nov). Since 28 Nov it is required for every new case: the site build fails without the look-up file and a `literature:` block in case.yaml (AGENTS.md). Its hits are pointers: read each one before writing its `says:` line. An AI literature search may add to these look-ups but never replaces them, and its references count only once looked up ([proposal, 28 Nov](../reviews/2026-11-28-literature-lookup-proposal.md)).
36. **For someone else's find, read the author's whole public record.** Duet ([TTC-0008](../cases/TTC-0008/REPORT.md)) was ranked without its author's pre-registered Sector 110 test (Zenodo, 6 Oct 2026), a newer version of their data record, or their approved TESS program for 2-minute data. All three were one Zenodo search away (`https://zenodo.org/api/records?q=<TIC>`), and the ExoFOP target page lists the author's uploads and the follow-up observations. For an outside claim, search Zenodo for the TIC number and the author's name, read the ExoFOP page's files and follow-up tables, and cite what is relevant. A forward prediction the author fixed in advance is credited to them (28 Nov 2026).
37. **Judge the same evidence the same way on every case, and list each check once.** Duet's page showed 4 failed tests because one pixel test had two rows, and it marked a 2.5% false-positive chance as a fail while Goliath's 2.5% was a caveat. When a test is redone, fold the old result into the new row or mark the old row as replaced. Above the 1.5% line, a TRICERATOPS FPP is a caveat unless it says a false positive is the likelier explanation. "NASA accepted it" means a TOI with status PC (planet candidate): worth following up, not confirmed (28 Nov 2026).
38. **Read every look-up hit, and search a star by the name papers use.** Two of the seven "new" third stars of the 29 Nov sweep ([TTS-0074](../searches/TTS-0074/README.md)) were published triples. For NLTT 51361 (LP 107-25) the look-up listed Irwin et al. 2018, but nobody read it. For HD 22220 the look-up searched SIMBAD's name "V* CU Cam" in ADS, which no paper writes (0 papers; "CU Cam" finds 5, among them Oblak et al. 2007 calling it a triple). Since 29 Nov `tools/literature.py` drops SIMBAD's type prefixes (`V*`, `*`, `**`, `NAME`, `EM*`, `Cl*`) before searching (test `test_ads_terms_drop_simbad_type_prefixes`). Before a search write-up says "new", read the abstract of every paper the look-up lists for that star, not only those on the case page (29 Nov 2026).

---

## Step 1. Getting the data

All light curves, TESScut image cutouts and star look-ups come through the shared cache, `lccache` (copy in [`tools/lccache.py`](../tools/lccache.py), guide in [docs/data-cache.md](data-cache.md)).

- Check the cache first; it downloads only on a miss.
- Bulk data (light curves, cutouts, Gaia epoch photometry) stays on each machine's local disk. It never goes in the shared project folder or in this repo: project storage is capped at 10 GB.
- Never hand-edit or delete cache files.
- If the shared folder fills (`CacheFullError` on tiny look-up writes), check `index/parts/` for several same-size `-merged-` copies before anything else: that was the cause on 29 Nov 2026 (eight copies, 0.8 GB). `lc.compact_index()` merges them with every row kept; since that date only one process tidies at a time (lease file), so this should not recur.
- An archive error raises `lc.FetchError`. Record that star as *unmeasured*.
- Any claim that something is new must quote the `fetched_utc` date of the TOI, CTOI, TCE or VSX list it was checked against, and the date of the literature look-up (lesson 35).
- If `archive.stsci.edu` resets every connection while `mast.stsci.edu` answers (28 Nov 2026, from about 10 UTC), the same light-curve files come through MAST's download service, `https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/<path after /hlsps/>`; [TTS-0061](../searches/TTS-0061/README.md) `scripts/srch.py` swaps `lc.lc_url` for that in the run script. Stars that hit the outage are *unmeasured*: drop their rows and search them again from scratch, real and upside-down alike.
- When several searches run at once on one machine, set `NUMBA_NUM_THREADS=1` for each: otherwise every process uses every core and four searches run no faster than one (TTS-0061: about 2 minutes per star each, under 1 with the setting).
- A star with no TESS-SPOC light curve is not skipped for good: try MIT Quick-Look (QLP) light curves (`lc.lightcurve(tic, 'qlp')`), which cover many more faint stars. Run the upside-down null and fake planets on the QLP data itself, since its noise differs (first done 26 Nov, [north-pole red dwarfs](../searches/TTS-0019/README.md)).

## Step 2. Write down every test

Every run writes one row per star and test to the shared verdicts table: the value, the cutoff, pass / fail / unmeasured / info, the code and cutoff versions, and the date ([docs/verdicts.md](verdicts.md), copy in [`tools/verdicts.py`](../tools/verdicts.py)).

- Before spending effort on a star, ask `vd.checked()` / `vd.explain(tic)` what is already known about it.
- Null runs and injection runs go in the same table, marked with `data_kind`.
- When a cutoff later turns out too loose, mark the old rows with `vd.supersede()`. Never edit them.
- A search's "nothing found" carries its completeness: run 2's "not shortlisted" is marked superseded because that search was blind beyond about 28 days.

## Step 3. Choose a sample and search

**Prefer candidates an amateur could follow up.** A batch can be limited to stars at TESS mag 12.5 or brighter (`transit.followup.stars`), and every survivor gets an expected ground S/N from ExoClock's small-telescope model (`transit.followup.signal`: 3,000 ppm or deeper, 6 h or shorter, S/N 6 with a 12-inch telescope). A ground telescope's 2-3" view shows whether the dip is on the target, which TESS's 21" pixels can't. It still can't weigh the object. (T16 study, 26 Nov.)

**Keep samples disjoint** so results add up: run 1 (M dwarfs, 20+ sectors), run 2 (M dwarfs, 10-19 sectors), run 3 (K dwarfs, Teff 3900-5200 K), single transits (Sun-like, Teff 5200-6500 K).

**Use the shared toolkit.** From run 4 on, every search calls [`tools/transit`](../tools/transit) ([docs/TOOLKIT.md](TOOLKIT.md)) instead of writing its own scripts. It does everything below, plus a second, all-data-at-once (coherent) score that finds long periods on stars with few sectors. Since 26 Nov that all-data score covers every trial period, not only long ones: the per-season score cannot add up weak dips across seasons, and on a star with unequal seasons that hid a known 20.9-day candidate (TOI-7709.01). When a change widens what the search looks at, repeat the upside-down run: with this one, none of 559 upside-down signals on the 500 calibration stars passes the other gates ([run folder](../searches/TTS-0026/README.md)). Since 27 Nov the all-data score also goes past 100 days, up to 400 days or half the data span (a period needs room for 3 dips); before that, nothing above 100 days could be found at all. The per-season score still stops at 100 days. **Score long orbits separately:** the deep scorecard has its own long-period lines (49 known TOIs at 20-200 days, 40 planted planets at 20-200 days), because the older lines only plant planets at 1-30 days and would not notice a long-period loss ([run folder](../searches/TTS-0053/README.md)).

**Periodic search** (runs 1-3):
- TESS-SPOC full-frame light curves, good-quality points only, 15-minute bins.
- Detrend with a running median: 0.5 d for M dwarfs, 0.75 d for K dwarfs so 3-5 hour transits survive.
- Box search, scored per observing season and summed (semi-coherent). Trial durations scale with the star: reference duration 0.065 d (M) or 0.13 d (K) × (P / 10 d)^⅓.
- Keep 10 peaks per star, and mask a found signal and search again, so second planets aren't lost.
- On active K dwarfs the SDE statistic broke (its noise estimate fell to zero). Run 3 replaced it with the dip/bump ratio: the strongest dip at that period divided by the strongest signal at any period in the same star's flipped light curve.

**Single-transit search:**
- 30-minute bins, 2-day running median.
- Slide boxes of 2, 3, 4, 6, 8, 11 and 15 hours; at least 70% of each box must have data.
- Score each event as its depth divided by the measured scatter of all boxes of that length in that sector (SES). That scatter includes red noise automatically.
- Downloads ran fastest as 4 processes × 12 threads: one 32-thread process was held up by FITS parsing.
- Continuous-viewing-zone stars (30-60 sectors) take ~2.5 min each to download cold. In an hourly run, search them in slices (~130 stars with 4 search processes plus a 12-thread prefetch, nearest the pole first) and queue the rest; vet peaks above the SDE floor of 12 only (vetting from 8 costs ~30 s per peak). (Hourly run 26 Nov, `searches/TTS-0014/`.)

**Ultra-short periods (under 1 day):** the toolkit search takes the period range as an argument (`periodic.search(..., pmin=0.2, pmax=1.0)`), so no code change is needed. Expect many high scores at the short end (0.20-0.25 d) in the upside-down run too; vet them all, and quote the null after gates, not the raw score. Nearby stars (within 14 pc) search at about 1 star per second on 4 processes from a warm cache. (Hourly run 26 Nov, `searches/TTS-0021/`.)

**Gaia search:** a dip-star finder that outputs a short list of allowed periods. A window must contain at least `MIN_EVENTS` separate transits, so one outlier can't make a detection. The period must then be confirmed from TESS (gate GA8).

## Step 4. Set the detection threshold from a null

1. Run the unchanged search on every light curve flipped upside down (flux → 2 − flux), clipping both directions as the real search does.
2. For single events, apply the same gates (including the asteroid gate) to the null.
3. The cutoff must sit above the null's maximum, or above the value a Gumbel fit predicts for the whole sample size. Record the number in a new calibration file.
4. **A signal predicted in advance** (28 Nov 2026, `calibration/prereg_null_v1.yaml`, `tools/transit/prereg.py`, test `null.prereg`). When the period and transit times were made public (a DOI, an ExoFOP upload or a TOI alert) before the data being tested existed, also run the fixed-period noise test on the data taken after that date. It measures the box at the predicted times against every box of the same period and duration at other phases of the real light curve and at every phase of the upside-down copy. The predicted dip must beat all of them and reach S/N 3. Fewer than 2 dips, 10 points in them or 40 null boxes is *unmeasured*. This test is added beside the whole-range null and never replaces it for a blind find. It was prompted by Duet ([TTC-0008](../cases/TTC-0008/REPORT.md)), so Duet is reported under both rules ([MOTIVATED_BY.md](MOTIVATED_BY.md)). No verdict moves on this test until data newer than the rule agrees: for Duet, that is the Sector 110 2-minute light curve.

Values found so far: shared toolkit, M dwarfs with 10-19 sectors, SDE 12.0 per-season score and 14.86 all-data score after the other gates (500-star null, `periodic_gates_v4.yaml`; re-derive on each new full sample); single dips SES 30.9 for dips under 6 h and 11.0 for 6 h or longer (`single_transit_gates_v2.yaml`); periodic M dwarfs (runs 1-2 code) SDE about 26 (0.1% survey false-alarm rate); periodic K dwarfs dip/bump ratio 37.2 (null maximum, `periodic_gates_v3.yaml`); single-transit Sun-like stars SES 30.9 after all gates (the maximum was 60 before the asteroid gate).

## Step 5. Gates, cheapest first

The cutoffs live in frozen calibration files ([calibration/](../calibration/)), and the periodic gates are code in [`tools/gates.py`](../tools/gates.py). Every gate is fail-closed.

**Periodic signals** (`periodic_gates_v2.yaml`; v1 is what run 2 actually used):

| Gate | What | Cutoff |
| --- | --- | --- |
| G0 | search statistic above the null | SDE > 26 (re-derive per sample) |
| G0b | not a TOI, CTOI, known planet, SPOC TCE or published catalogue candidate (T16 Planet Hunt) at any period ratio n/m ≤ 10 | 0.3% match |
| G1 | light-curve vetting: SNR, odd/even (errors from the scatter of single transits), secondary eclipse, out-of-transit structure, rotation alias (1x, 2x, ½x spin), starspot echo (3-25x, ⅓x, ¼x spin, v6), no single event > 30% of the signal | SNR > 7; odd/even and secondary < 3σ; out-of-transit χ²/dof < 3; spin echo within 0.05% (spin power > 0.05) |
| G1b | consistency: median / mean single-transit depth | > 0.5 |
| G1 seasons | at least 2 seasons, each SNR > 2 (one season leaves nothing to check against) | |
| G2 | transits observed | ≥ 3 |
| G3 | planet size from depth and star radius | < 8 Earth radii |
| G4 | duration vs expected for this star | ratio 0.25-2 |
| G5 | eye check of a one-page plot, including the **full** phase fold (repeated dips at phase 0.2 or 0.25 mean the period is a multiple) | minutes |
| G6 | pixels: dip on the target (step 7) | ~10 min per star |
| G7 | held-out data: newer TESS sectors the search never used | dip at the predicted time and depth |

G7 in the toolkit (27 Nov): no search so far kept sectors back, so the toolkit holds data back after the fact. `holdout.split_half` fits the signal on half of its observed dips and looks for the other half where they must fall, both ways round. It is recorded and shown for every candidate that reaches the deep tests, and cannot change a verdict until it has been scored on settled candidates and upside-down light curves (`deep_tests_v6`).

Only signals that pass G0-G7 get the expensive tests in step 7.

**Single events** (`single_transit_gates_v1.yaml`): K0-K1 known objects, C0-C10 data quality (camera-wide common mode, coverage, gaps, flags, background, centroid, symmetry, nearby bumps, quiet star, re-measured depth), P1-P2 physical size and duration, A1 no known asteroid within 3 arcminutes (SkyBoT, TESS observer code C57), then SES above the null.

**Gaia vetting gates for any periodic candidate** (`vetting_gates_v1.yaml`, code [`tools/vetting_gates.py`](../tools/vetting_gates.py)); seconds per star, run with G0b:

| Gate | What | Cutoff | Held-out score (settled TOIs) |
| --- | --- | --- | --- |
| VG1 Gaia EB neighbour | a Gaia DR3 `vari_eclipsing_binary` source 2-120" away at the same period (ratio 1, 2, 1/2) and bright enough to make the dip | 0.5% period match | 0/623 planets failed; 62/502 false positives caught; works mainly for P < 4 d |
| VG2 Gaia RV scatter | epoch scatter `radial_velocity_error x sqrt(2N/pi)` (rv_method_used = 1 only) | > 8.42 km/s fails | 8/484 planets failed; 96/380 false positives caught |
| (info) Gaia RV, Katz cut | rv_chisq_pvalue < 0.01, rv_renormalised_gof > 4, >= 10 transits | | 13/477 planets failed (borderline), 102/378 caught |

Rejected in the same study (don't use as gates): RUWE > 1.4 (5.8% of planets lost), ipd flags, the egg-shape mass test, and per-sector depth vs `CROWDSAP` (5.4% of planets lost: `CROWDSAP` is itself uncertain).

**Gaia light curves** (`discovery-gaia-dr4/scripts/gaia_gates.py`, GA0-GA8): includes the Gaia scanning-law periods (6-hour spin and 63-day precession harmonics), the DR4 per-CCD consistency (a real dip shows in at least 7 of 9 CCDs), a colour check, Gaia blend indicators, an asteroid gate using observer code 258 (Gaia), and a TESS period check.

## Step 6. Prove the gates work, both ways

- **Go red:** every gate stops a fake input built to fail it ([tests/test_gates_go_red.py](../tests/test_gates_go_red.py)).
- **Fail-closed:** empty, NaN and missing inputs never pass.
- **Mutation canaries:** switch each gate off in turn; some test must then fail. If none does, nothing protects that rule. (The canary showed the depth > 0 gate is backed up by the size gate, which is now written down.)
- **Known answers:** the gates must reproduce what really happened on real stars ([tests/expected_values.json](../tests/expected_values.json)): 15 run-2 stars and their recorded first-failed gate, TIC 38699429.01 passing, and the two known false positives that the old period-ratio list let through.
- **Perturbation and determinism:** nudging inputs by 0.1% doesn't flip a verdict, and the same input gives the same output.
- **Can it go green?** Run the gates on known planets the search recovered. Run 3: 43 of 69 pass (62%), so the gates lose more than a third of real planets, mostly on out-of-transit χ² and white-noise odd/even errors.
- **Completeness per run:** recover the known TOIs in *this* sample; don't quote another run's number (run 1: 52 of 58; run 2: 12 of 24; run 3: 68 of 102 in the top 5 peaks).
- **Injection-recovery:** put fake transits into real light curves and run search plus gates (600 single transits in the single-transit run).
- **Fresh stars (overfitting check, 29 Nov 2026):** once a month, score the current method on a newly drawn set of stars nothing has used (settled planets and false positives, upside-down stars, realistic fakes), with the rules and seed fixed first, and compare with the fixed scorecard ([FRESH_SCORECARD.md](FRESH_SCORECARD.md)). Fresh sets are never part of the ratchet and never used to choose between versions of a gate.

Run `pytest tests` and `python3 tools/frozen.py` before trusting a change.

## Step 7. The expensive tests (survivors only)

| Test | How | Rule |
| --- | --- | --- |
| SPOC's own centroid | if a TCE exists, read `tce_dicco_msky` first | an offset pointing at a neighbour is a cheap early kill |
| Pixels: which star dims? | difference image per sector, offset measured relative to the target's own position, averaged on the sky; then fit every Gaia star within 60-100" as the sole source; control: a fake dip injected on the target must come back on the target | the target must be the best host |
| Faint-neighbour limit | a source must at least lose the light that is missing: Δmag_max = −2.5 log₁₀(lost flux / target flux); combine with the shape limit | list every catalogued star inside the limit (Gaia, VHS) and which test kills it |
| Own star parameters | 2MASS Ks + Gaia parallax (Mann 2015/2019) for M and K dwarfs; Gaia G + bolometric correction for Sun-like stars | gives an independent density |
| Free-density transit fit | batman + emcee, exposure-integrated, no density prior, jitter per cadence | density within 3σ of the star's; grazing fraction small. The test assumes a circular orbit, so also report how oval an orbit would explain any mismatch (`stellar.density_eccentric`, information only) |
| Shape test | fit larger objects at any grazing angle and any dilution | brown-dwarf-sized and grazing-binary solutions excluded |
| LEO-Vetter (Kunimoto et al. 2025) | `pip install leo-vetter`, FA and FP thresholds, on all data and on held-out sectors | must pass; never the only vetter |
| TRICERATOPS | false-positive probability; needed two patches (see `cases/TTC-0007/scripts/TRICERATOPS_PATCHES.md`) | report raw and after removing scenarios the pixels exclude (since `deep_tests_v7` the toolkit does this inside the tool: neighbours the pixel test clearly excluded, by Δχ² > 25 with a passing pixel test, get no nearby-star scenarios, and 5 extra runs with every neighbour in are kept beside the score). Score the final fit (its depth, period and mid-time), give the tool one cadence with that cadence's exposure time and scatter, average about 20 runs, quote FPP and NFPP with their run-to-run range, and keep the inputs next to the score |
| Companion host | refit with the density of each possible unseen companion star | report the masses excluded (Δχ² > 25) and disfavoured (Δχ² > 9); halve Δχ² for red noise |
| Gaia vs peers | RUWE, ipd_frac_multi_peak, excess noise, BP/RP excess against ~5,000 similar stars | flag anything above the 97.7th percentile |
| Old photographs | DSS plates from before the star moved to where it is now | nothing hiding behind it |
| Why didn't NASA find it? | SPOC-style S/N from the light-curve header CDPP, compared with SPOC's 7.1 | explains a missing TCE; first make sure it is missing from both NASA lists (step 8) |
| Odd/even power | inject an eclipsing binary at twice the period | report the smallest difference detectable, not just "passed" |
| Make every check fail once | inject an empty light curve, unequal eclipses, a secondary, a V shape and a too-large eclipse | each must be caught by at least one test |
| Archival spectra | ESO archive, RAVE, GALAH, Gaia flags; LAMOST only north of Dec −10° | note what exists |
| Gaia warnings that rule out (`deep_tests_v4` `rule_out_tests`, 27 Nov) | `gaia.eb_neighbour` (a Gaia eclipsing binary within 2' at the same period, bright enough to make the dip), `gaia.rv_epoch_scatter` (> 8.4 km/s), `gaia.companion` (a Gaia orbit at the transit period with a companion over 13 Jupiter masses even at its minimum) | a clear warning rules the candidate out; no warning or no Gaia data changes nothing, so it can never hold a candidate back or count as a pass ([scoring](../searches/TTS-0039/REPORT.md): held-out half 0 of 670 planets lost, 28 of 719 false positives caught) |
| Second opinions, information only | Gaia DR3 star size and temperature (`star_params_v1`), LAMOST spectra (`lamost_v1`), Hipparcos-Gaia motion change (`pma_v1`), Gaia flags (`gaia_flags_v1`), aperture-size test (`pixel.aperture_growth`, recorded only) | shown on the report with outcome `info`; never changes a verdict. A new source enters this way and becomes a test only in a later PR scored on the settled-TOI answer key ([DATA_SOURCES.md](DATA_SOURCES.md)) |
| NASA's full-frame detection report | read by the toolkit at MAST (`known.ffi_check`, test `known.ffi_tce`, lesson 8) | information only; quote it before any "NASA did not detect it" sentence |

Pan-STARRS neighbours were tried as a blend check on 300 settled TOIs (27 Nov) and did not separate planets from false positives (29 against 25), so they are not a test ([report](../searches/TTS-0043/REPORT.md)). `lccache.ps1_cone` stays for looking at single cases.

For a single transit, add: a second pipeline (QLP), light curves of all nearby TESS stars at the event time, the Gaia RV scatter, and a period estimate that excludes every period that would have put a second transit into observed data.

## Step 8. Star cases (eclipsing binaries and timing wobbles)

From the stellar re-test:
- Fit each eclipse in a window centred on its own previous time (3 passes); a fixed window clips eclipses that have moved. Widening the window must not change the result.
- Noise ceiling: copy the star's own eclipse into quiet parts of its own light curve (12 phases) and measure the fake "wobble". A real wobble must be at least 5× the largest fake.
- Recover an injected wobble at full, half and quarter size. If the period doesn't come back, report only "a real curvature in the timing".
- Average the primary and secondary timings (a third star moves both the same way) and track half their difference (a turning orbit moves them oppositely).
- Physics check: the third star's mass must fit the system's Gaia brightness.
- Gaia's acceleration or orbit solution is independent support, but only if its period fits.
- Two-sphere eclipse fit plus Gaia/2MASS star parameters: the predicted brightness must match Gaia's.
- Clip gross outliers first, and check χ²r before using any fit (one fit failed silently at χ²r ~ 10¹⁰).
- **Before calling a planet-gate reject a "binary"** (close-binary check, 2026-11-26): a smooth wave at half the search period folds into a "dip" plus an equally deep "secondary eclipse", which is also what spotted, fast-spinning stars do. First fit a sine wave at half the period: if it explains the fold and the two low points are equal, there is no eclipse. Then fit its size and timing in every sector (`stellar.phase_coherence`, info only): eclipses and egg-shaped binaries stay locked, spots drift or change size. Check VSX and Gaia DR3 variability tables before calling any variable new. Three red dwarfs flagged as likely pairs in the QLP run turned out to be spotted stars this way.

**Timing a whole sample** (hidden third stars round 2, 28 Nov; [notes](../searches/TTS-0061/PROCESS_NOTES.md)):
- Check every pair's period before timing (`searches/TTS-0061/scripts/etv2.py` `period_check`). Odd and even main eclipses that differ by more than 5σ and 10% mean the period is twice the catalogue's. An eclipse at half phase as deep as the main one means twins or half the period: halve only if a separate dip shows up at the half period. On Carousel this halved 20.589 d to 10.294 d without being told; in the 363-pair sample it halved 20 periods and doubled 4.
- Per-sector averages must accept a single eclipse per sector (with its own error); needing two kept only 8 of Carousel's 42 sectors.
- Before the 12-fake ceiling, run a sample-wide null: one fake per star, the star's own eclipse copied to a quiet phase (at least 3 eclipse half-widths from both real eclipses) at a constant period, timed and scored like the real eclipses. Send only stars above the fakes' 95th percentile to the 12-fake ceiling; the 5x rule there decides. Stars with no quiet room are *unmeasured*.
- Fit a third-star orbit to every eclipse time, not to sector averages (a 400-day orbit changes by minutes within a sector), with a separate zero point for the shallower eclipses and errors scaled to χ²r = 1.
- When Gaia DR3 has an orbit, fix its period, eccentricity and periastron time (days from 2016.0 = BTJD 389.0) and fit only size and orientation; report how much of the timing change it explains.
- Pixel test for a timing case: stack each eclipse at its own measured time, take the target as the nearest Gaia star after proper motion (not a fixed 1″ match: HD 160861 sits 1.3″ from its catalogue position), and quote the mean offset with an error from the sector-to-sector scatter (`searches/TTS-0061/scripts/pixel3.py`).
- Novelty: match Czavalinga et al. 2023 (J/A+A/670/A75) by Gaia DR3 id, not TIC. The 2024 and 2026 north-pole timing papers (arXiv 2402.01486, 2604.04004) are not on VizieR; take their TIC lists from the arXiv source.

**Timing the whole catalogue** (third-star sweep, 29 Nov; [notes](../searches/TTS-0074/PROCESS_NOTES.md)):
- Pick the sample from the TESScut footprint (no download): at least 3 sectors and at least 40 sectors between the first and last. Count the 2-minute sectors after the download and report both numbers (1,696 of 2,295 pairs had 3 or more).
- Set the shortlist cutoff from the same sample's own null every time: it scales with the number of sectors (410 here, 3,098 in round 2).
- Sort the pairs that beat their own noise by rules written down before reading the fits: at least 7 sector averages; both eclipses moving together; period pinned to 10% and no longer than 1.5 times the data; minimum third-star mass under 5 Suns.
- Keep Gaia DR3 ids as text: written as floats they lose their last digits.
- Before a timing candidate becomes a case (29 Nov case follow-up, [notes](../searches/TTS-0074/PROCESS_NOTES.md)): re-scan the outer period with at least 160 trial periods held fixed in turn (`searches/TTS-0074/scripts/period_scan.py`); the sweep's 30-period fit stopped in the wrong valley for NLTT 51361 (230 days instead of 322). Then run a hold-out fit from scratch on the first 70% of eclipses with a pass rule written before the run (`holdout.py`), and a brightness-and-colour check for the third star's light (`light_check.py`, tests `etv.holdout_forecast`, `star.third_light`).
- Literature misses on HD 22220 and NLTT 51361: see item 38 above (SIMBAD prefixes now dropped by `tools/literature.py`; read every paper the look-up lists before calling a star new, since a paper that only shows up as a SIMBAD reference can still be the discovery).
- When a paper lists a third star's speeds, test them against the timing orbit: fix the orbit, fit only a zero point and the scale m12/m3 (`rv_check.py`, test `rv.tertiary_orbit`).

**Eclipses on a star with a Gaia orbit: the Gaia timing test** (triple-star leads follow-up, 29 Nov; [notes](../searches/TTS-0073/README.md)):
- When the eclipsing star has a Gaia DR3 orbit, test the eclipse times against the light-travel delay that orbit predicts: fix Gaia's period, eccentricity and periastron (and the orientation, `searches/TTS-0072/scripts/orbit.py`), fit only its size `c` with zero points and period. Thiele-Innes C, H of an AstroSpectroSB1 solution are in AU; an astrometric-only orbit leaves the sign open. Test name `etv.gaia_orbit_timing`.
- Rule: `|c|` above 5 times the largest of 12 fakes (the star's own eclipse planted at quiet phases, timed the same way) and above 5 sigma, the planted Gaia delay recovered within 0.3, and at least 5 sectors timed (with 3 sectors a zero point, a period and `c` fit any three points). Then leave out each season in turn: the sign must hold.
- The sign of `c` (is the pair the star Gaia sees, or its partner?) was not confirmed on four published triples (mixed signs); do not read it until it is.
- Time every sector: refine the period on the whole baseline before timing (a search period drifts by more than an eclipse width over years), allow 10- and 30-minute images (TTS-0060's `local_norm` needed 20 points beside each eclipse and silently dropped every 2018-2022 full-frame sector), and add aperture photometry of TESScut cut-outs for sectors with no SPOC light curve. Check "sectors timed" against "sectors observed" for every star.

**Slow third stars and heavy companions** (settle-leads run, 27 Nov; TIC 167304040's third star now has a measured 16-year orbit, [notes](../searches/TTS-0029/PROCESS_NOTES.md)):
- When a timing drift is too slow for TESS alone, add older ground-based eclipse times. ASAS-3 (2000-2009, V < 13, Dec < +28°) needs no login. Build an eclipse template from TESS, fit one time shift per ASAS season (depth and zero point free, bootstrap errors), use grades A and B, and add 64-65 s to ASAS times (HJD, UTC) to compare with TESS (BJD, TDB).
- Three controls before trusting the longer orbit: a hindcast (fit TESS only, score the old points with nothing adjusted), leaving out each old season in turn, and hiding the fitted orbit at the real dates and recovering it.
- Time each TESS sector in every pipeline (2-minute, TESS-SPOC, QLP); they should agree (0.1 minutes here) and fill each other's gaps.
- A third star of about a solar mass or more must add light. Check third light in the two-star eclipse fit and Gaia's absolute brightness against the pair's; no extra light contradicts the third star (or means a dark one).
- **Weigh the eclipsing pair from archive spectra before quoting the third star's mass.** The minimum mass depends on the pair's mass: an assumed 2.4-2.8 Suns gave 1.2 Suns, one public GALAH spectrum gave 1.9 Suns for the pair and moved it to 1.0. Look up GALAH, RAVE, TESS-HERMES and the Gaia DR3 two-body tables for every eclipsing-binary case; cross-correlate a high-resolution spectrum with a sharp-lined single star of similar temperature from the same survey. Never trust a survey's single-star velocity, temperature or metallicity for a double-lined star, and check Gaia's double-lined solution (its period can be wrong: 0.756 d against 5.819 d here). Plant fake third stars in the line profile before writing "no third star seen" (code: `cases/TTC-0005/spectrum/`; tests `spectrum.double_lined`, `spectrum.third_lines`).

**Fast third stars: a full orbit model** (Jitter orbit fit, 28 Nov; [notes](../cases/TTC-0004/orbit-model/README.md)):
- When the timing shifts are larger than light travel can explain (hours, not minutes), the third star is close enough to pull the pair's own orbit. Fit an N-body model (`rebound`, the pair and third star together) to every eclipse time, plus the eclipse depth or impact parameter, which also changes as the pair's orbit turns.
- Time the second eclipse too once the period check finds it: it gives the pair's eccentricity and orientation, which the main eclipses alone leave free.
- Give the eclipse-shape scale a physical prior (the star's size from the TIC and Gaia FLAME); without one it ran to its bound. If the data still pull away from the prior, mark the quantities that depend on the pair's tilt as not trusted.
- Search periods widely (here 70-3,000 d, and short periods) and quote how much worse the next-best answer is.
- Plant two orbits unlike the best fit and recover them from scratch, not only the best fit: here a 700-day orbit came back, a 1,300-day one only roughly.
- When forecasting a Gaia photocentre wobble, include the third star's own light (it shrinks the wobble: 1.16 to 0.98 mas here).
- Test names: `etv.period_check`, `etv.orbit_fit`, `etv.holdout_forecast`, `etv.injection_recovery`.

**Full three-star model of a timing case** (Metronome, 28 Nov; [notes](../cases/TTC-0002/orbit-model/README.md)):
- Reuse Carousel's gravity-and-eclipse model (`cases/TTC-0006/orbit-model/scripts/photodyn.py`); import it, don't copy it. Find the outer orbit first with a cheap timing-only fit from a few hundred random orbits (each window timed against one fixed eclipse shape), then fit every eclipse point from the best few. Random starts straight into the full fit mostly stall in worse minima.
- When Gaia DR3 has a double-lined orbit for the pair, use it as the mass prior (both speeds weigh the pair), with its errors widened because Gaia assumed a constant average speed.
- Weigh the third star's light three ways and report all three: the eclipse shapes (third light free and held fixed), the system's total brightness against the pair's from the fitted sizes, and Gaia DR3's acceleration solution re-made from Gaia's predicted look times and scan directions (`gaia_scan.py`, GOST file in `docs/gaia_dr4_n6_windows/`). The masses barely depend on it; Gaia's loop size depends on it entirely.
- A published pulsation frequency can be the orbit's own harmonic: divide it by the orbit frequency before treating it as pulsation (Metronome's 0.50 per day is exactly twice its orbit frequency).

**Light-travel orbit fits and a Gaia DR3 back-check** (Waltz and Beacon, 29 Nov; [notes](../cases/TTC-0026/orbit-model/README.md)):
- When the timing swing is minutes (light travel, not the third star's pull), fit the light-travel orbit to every main and second eclipse time with a free zero point for the second eclipses and a jitter term, sampled with emcee from a grid of starting periods. Check first, with the analytic formula, that the pull's own timing effect is small next to the eclipse errors, and say so when it is not (Beacon: 0.2 minutes against 0.06-minute errors).
- Build the eclipse template from 2-minute data only; time 30-minute frames against it smeared by the exposure.
- Re-make Gaia DR3's acceleration solution from each sampled orbit at Gaia's predicted look times and scan angles (GOST), for an ordinary third star (light from a main-sequence table) and a dark one, and keep the draws that match DR3's rotation-free numbers (size of the acceleration and jerk, the angle between them, the Hipparcos-Gaia speed difference when published) within 15% (30% as a check). A light case that never matches is ruled out; a timing orbit that never matches is a tension to report, with a scan over fixed outer periods showing which period each data set prefers.
- Hold-out: refit from scratch without the last 1.5 years and score the forecast of the held-out eclipses (fraction inside the forecast's 95% range).
- Test names: `etv.period_check`, `etv.ltte_fit`, `etv.holdout_forecast`, `etv.gaia_dr3_backcheck`.

**Pixel test when the target control wobbles** (settle-leads run): inject fakes of the real lost light on the target *and* on the named neighbour at 3-5 other phases (five or more is better) and compare the real dip's score with both sets. The neighbour is excluded only if the real dip sits more than 3 scatters from the neighbour fakes and less than 3 from the target fakes; if the two sets overlap the test has no power (*unmeasured*). Use every sector, not a sub-sample. This is a case script (`searches/TTS-0029/scripts/pixel/`), not a toolkit gate yet; promoting it is a testing-flow PR.

## Step 8b. Special searches

**White dwarfs** (white-dwarf search):
- Sample from the Gentile Fusillo et al. 2021 Gaia catalogue; which stars have 2-min data comes straight from the TESS per-sector target lists (match both position epochs, then drop matches where the TIC magnitude differs from Gaia G by more than 1).
- Clip only upward spikes (white-dwarf transits are 10-100% deep and a two-sided clip would remove them); cap each point at ±8σ before the periodic search, in the real and null runs alike.
- The fast folding algorithm (`riptide-ffa`) is about 40-170 times faster than a box search on unbinned 2-min data. Skip period octaves longer than a third of the data span, or short sectors crash it.
- Pulsating white dwarfs score high in both orientations; the dip/bump ratio gate (real power / upside-down power, > 3) removes them.
- Known answer: WD 1856+534 b was recovered blind (P 1.40800 d).

**Hot subdwarfs** (hot-subdwarf search, 27 Nov, [`searches/TTS-0044/`](../searches/TTS-0044/README.md)):
- Reuse the white-dwarf search with box lengths for a 0.2 Rsun star (`calibration/sdb_gates_v1.yaml`): periods 0.05-5 d, FFA duty cycle up to 25% (a red-dwarf eclipse covers up to ~28% of a 0.05-d orbit; 5% would miss it).
- Sample: Culpan et al. 2022 known hot subdwarfs on the 2-min target lists. Cross-match published variable-subdwarf lists (Barlow 2022, Wang 2023, Schaffenroth 2019, Kupfer 2015, Sahoo 2020/2023, Van Grootel 2021) as well as VSX.
- One large-amplitude variable (a ~25% swing every 6.4 h) set the upside-down maximum at SDE 1,354, six times the next value: a 6-h running median can't follow it. Keep the strict cutoff, report completeness at both, and fix it in a v2 (fit big short-period waves out first).
- Stars with one sector can't pass the two-sector rule. When upside-down one-sector peaks stay low (here SDE 13), check the strong real one-sector signals by hand against VSX (three known HW Vir systems, including HW Vir itself, sat there).
- **Full-frame data** (hot-subdwarf candidates with no 2-min data, 27 Nov, [`searches/TTS-0048/`](../searches/TTS-0048/README.md)): remove every star on a 2-min target list first (1,403 of 2,479 candidates). TESS-SPOC full-frame light curves exist for almost no hot subdwarfs (16 of 1,043), so use QLP (`KSPSAP_FLUX`, `DET_FLUX` from sector 91); 637 of 1,043 had neither and need TESScut photometry. Use only the 10-min and 200-s sectors (27+): a 10-20-min eclipse is mostly smeared out in a 30-min exposure. Search each sector at its own cadence (shortest box = one exposure), use 20-160-min one-off boxes, and plant fakes averaged over each exposure. The 2-min strict cutoff does not transfer: pick stars for hand checks with the slice's own upside-down level and make no claim from it. Check the strongest real signals against VSX neighbours within ~2' too: QLP apertures pick up a neighbour's eclipses or waves (three of the twelve strongest here).
- **Published-binary lists** (TESScut slices 3a/3b, 27 Nov, [`searches/TTS-0052/`](../searches/TTS-0052/README.md)): read every table of Sahoo et al. 2020 (J/MNRAS/499/5508, tables 1-5; table 4 holds HW Vir candidates) and the 2025 HW Vir catalogue (J/A+A/693/A268, tables A4-A9, period columns `PerG`/`PerT`), not just Sahoo tables 1-2: slice 3a missed a published HW Vir binary that way. For a signal at a VSX neighbour's period, confirm with the Gaia DR3 eclipsing-binary table (`gaiadr3.vari_eclipsing_binary`, period = 1/frequency; Heidelberg TAP works when the ESA archive does not).

**Re-vetting an undecided TOI** (TOI-7871.01):
- Pick candidates where vetting tests can decide: TFOP disposition PC or APC, SNR > 25, 8+ sectors, Tmag < 12.5, P < 30 d, and no follow-up observations on ExoFOP yet, so we don't duplicate TFOP work (13 of 5,322 qualified on 26 Nov 2026). Prefer ones with a checkable red flag.
- Add the egg-shape test (lesson 14) and a Gaia RV-scatter limit: for `rv_method_used` = 1, the epoch scatter follows from `radial_velocity_error` and the number of epochs, and a companion must not make more scatter than that.
- Profile the companion-host test over a grid of densities and report the allowed range, not one comparison.
- TRICERATOPS can silently skip all background scenarios and still print a number. Check its log for "No field-star population available" and treat that number as unmeasured. The toolkit now reads the captured log itself (`outcome.outage_in`): a line saying a service was down or a star list was missing makes the result unmeasured. That check found on its first real run (27 Nov) that the toolkit's own Gaia look-up for the tool had been failing quietly, so every toolkit score before that date left out the six background-star scenarios. Scores made before the fix should be re-run, not quoted.

**Circumbinary planets** (circumbinary hunt):
- Remove the eclipses carefully: re-fit each binary's period from its own data first, and check the eclipse-timing fit's quality before using measured eclipse times as a mask.
- Any "is it strictly periodic?" gate needs a chance-coincidence calculation; the first version removed every dip of TOI-1338 b.
- The catalogue of binaries includes some hot-Jupiter hosts listed as eclipsing binaries.
- Search on the corrected clock (`transit.circumbinary`): move each timestamp by where the star was, try a range of swing sizes capped by physics, then run the ordinary box search.
- Count evidence per passage, not per crossing: around a fast binary one flare can fill three predicted crossings a few hours apart.
- Cut eclipses out against a smooth curve through the binary's brightness wave, not a flat level (the flat level removed a median 23% of each light curve; the curve removes 10.6%).
- Never clip deep downward points as "wild" below 5% depth: a large planet's dip is one of them.
- Compare every survivor with the same star's own upside-down result; dips from spots and eclipse leftovers only go down, so the sample-wide upside-down cutoff understates them.
- Known weak point: one lone strong event on a star fills the list of peaks and hides a real repeating signal (114 of 187 missed planted planets). Masking it, or capping each point's weight, did not help (2026-11-28): such stars have many strong events, and muting single ones lets groups of flares through the upside-down run.
- A fix that looks good on a dozen hand-picked hard cases can lose on the full sample: judge it by the full upside-down and planted passes, with the cutoff re-derived, before making it the default.

**Checking someone else's candidate list against TESS** (Gaia DR3 transit candidates, 27 Nov):
- Cross-match the whole list first: 185 of Gaia's 214 `vari_planetary_transit` stars already host a known planet or candidate.
- Check the listed period directly (box fit within 0.5% of it, also on the upside-down light curve) **and** run the full search: Gaia's period matched the known one for only 48 of those 185 hosts, and TESS found the unlisted signals at 3x, 1/3 or 3/4 of Gaia's period.
- Stars with neither a TESS-SPOC nor a QLP light curve can still be checked with simple photometry from TESScut image cutouts (`searches/TTS-0041/scripts/s05_tesscut.py`); QLP files from sector 91 on carry `DET_FLUX` instead of `KSPSAP_FLUX`.
- Giant-sized dips (8-22.4 Earth radii if on the target) are judged with `giant_gates_v1`, not the small-planet set, whose size gate (under 8) can never pass a giant planet. The two sets split signals by size. Passing still only makes a candidate: a brown dwarf or a very small star is the same size, so radial velocities decide ([validation](../searches/TTS-0054/README.md)).

**Transits of companions with a known orbit** (Gaia DR3 low-mass companions, 27 Nov):
- Match Gaia DR3 ids to TIC with a small cone per star (0.006°) and the TIC GAIA column (DR2 id); fall back to the nearest star with |Tmag - G| < 1.5. Big TIC-by-id queries hang; small cones don't.
- Before searching, compute how much of each orbit TESS watched (fold the good TESS times at the Gaia period, in bins one transit-duration wide) and the expected number of transits it could have caught (transit chance R*/a times that coverage). A negative is only as strong as that number; say it.
- Search single dips with the toolkit's single-dip search and gates, plus a repeating-dip search confined to the Gaia period ± 3σ. The window search's SDE is meaningless on so narrow a grid, so compare its box-search power with the upside-down powers of the same stars instead.
- The planet gates are built to reject anything bigger than 8 Earth radii (G3_size) or with fewer than 3 transits (G2_ntr), which a transiting brown dwarf at hundreds of days would fail by design. List signals that fail only those gates for a look by eye, and never count them as passes.
- Plant fake companion dips (Jupiter- and Saturn-size, the star's own transit duration for that orbit) to measure what the single-dip gates keep.

**Doubly eclipsing systems: a second eclipse period** (29 Nov; [searches/TTS-0075](../searches/TTS-0075/README.md)):
- Fold the light curve at the pair's catalogue period, divide by the folded median profile (10-minute phase bins), and drop the catalogue eclipse windows (1.5x their width) so timing wobbles there cannot leave fake dips. Then run the toolkit's periodic search on what is left (0.3-40 d), real and upside-down the same way.
- Throw out any period within 0.3% of a ratio n/m (n, m up to 10) of the pair's period. Use the frozen periodic gates that apply to a second pair (depth, S/N, single event, consistency, seasons, rotation, echo), not odd/even, secondary or flatness, and set the cutoff from the upside-down run (`pipeline.null_cutoffs`).
- A signal found at the same period in the upside-down copy is a smooth wave (pulsation), not dips. A strong "second period" close to the catalogue period is usually the catalogue period being wrong: fold at both before believing it.
- Near-contact pairs (morphology near 0.6) lose about half the light curve to the eclipse windows and often leave too little to search; they are recorded as not measured.
- Test name `deb.second_period`.

**Transit-timing variations** (TTV search):
- Time each transit in two stages: a wide box scan first (large swings, ±9.6 h for TOI-216 c, escape a fixed window), then a fixed-shape fit around it.
- Noise baseline: the planet's own transit injected at other orbital phases of its own light curve and timed with identical code; separate sets for calibration, held-out noise and injected wobbles. Scale each star's errors by its fakes (never down).
- One outlier rule for real and fake alike (error > 5× median, or > 5 robust σ from a straight line); without it one bad time set the null maximum.
- Cutoffs (`ttv_gates_v1.yaml`): calibrated Δχ² above the maximum of all fakes, wobble > 5× the star's own-fake maximum, timing not tracking depth, survives dropping a sector.
- Cross-match the TESS timing catalogues (Ivshina & Winn 2022, Wang et al. 2024, Naponiello 2025, Nabbie et al. 2026) and check Gaia two-body orbits: an orbit at the transit period means a star.

**Heartbeat stars** (flashes at closest approach in eccentric binaries; [searches/TTS-0046](../searches/TTS-0046/README.md)):
- The toolkit's box search can look for brightenings by searching the flipped light curve; the null is then the same search the right way up (dips).
- Plant fake heartbeats with the Kumar et al. (1995) tidal shape before trusting any gate. The planet gates fail every one: the dip beside the flash trips G1_sec and the wave around it trips G1_oot. Leaving those two out lets pulsating A/F stars into the null and the cutoff rises above every fake (SDE 470 / 1280). A flash-versus-dip "lopsidedness" ratio does not separate them either (6 of 13 fakes below 1).
- Until a heartbeat-shape matched filter and pulsation pre-whitening exist, record such signals as *not measured*, never pass or fail.
- When MAST's TIC cone search is down, get TIC ids by matching a Gaia selection (Heidelberg TAP, 1-degree Dec strips) to the TESS-SPOC per-sector target lists (`hlsps/tess-spoc/target_lists/sNNNN.csv`, 3").

**Black hole companions from Gaia wobbles** (Gaia DR4 Search 4, frozen 28 Nov before DR4; [docs/gaia_dr4_black_holes](gaia_dr4_black_holes/README.md)):
- Learn from the known ones first: Gaia BH1, BH2 and BH3 set the recovery test. They must pass, and published impostors must be ruled out, before any new candidate is believed.
- **No RUWE cut.** An orbit this big raises RUWE (BH1-3: 3.4-9.2), so the usual RUWE < 1.4 cut deletes every real black hole host.
- Use the mass function's lower 2σ bound (> 3 Suns). It needs no star mass, and a glowing partner would only make it heavier. Where a star mass is needed, use its lowest value (Gaia's FLAME masses can be badly off for giants: BH2 2.6 vs 1.07 Suns).
- Bad orbit fits are the main trap: very stretched orbits and implied masses of 100+ Suns. Check that Gaia's own speeds swing as much as the wobble predicts, and refit the positions ourselves from scratch, with time-shuffled copies as the upside-down run.
- Test a hidden *pair* of ordinary stars, not just one, as the alternative to a dark partner.
- Our own refit (GB5, `bh_gb5.py`, 28 Nov): fit DR4's per-transit along-scan positions from a periodogram plus 20 random starting periods, never from the Gaia team's orbit; the upside-down copies shuffle the single-star residuals among transits (scan geometry kept); go-red self-test: a planted orbit must pass, its time-shuffled copy and a no-orbit star must fail.
- The mass function is far below the partner's real mass when the visible star is Sun-like, so neutron-star partners (1.3-1.9 Suns) give mass functions of only ~0.3-0.9 Suns: don't expect them on a list cut on the mass function alone (TTS-0064).

**Self-lensing flashes** (brightenings from a white dwarf lensing its partner, 28 Nov, [`searches/TTS-0067/`](../searches/TTS-0067/README.md)):
- Sample: Gaia DR3 orbits whose wobble is too big for any partner that shines (AMRF above the one-star and close-pair limits, Shahaf et al. 2019) and whose tilt is 80-100 degrees.
- Search the flipped light curve (2 - flux) with the toolkit's single-dip search; the upside-down run is the same search on the unflipped light curve. Flip before any processing so both runs are detrended and clipped the same way (the single-dip detrend protects dips, so searching with `sign=-1` would treat the two runs differently).
- Apply the frozen single-dip quality gates to real, upside-down and fake events alike. Expect real eclipses in the upside-down run: on these stars they set the short-event cutoff (181 here), and they are leads in their own right (a dip of several percent means the dark partner is probably a pair of stars).
- Predicted flashes are often longer than the search's 15-h longest box (median 13.6 h here); quote the expected number of lined-up stars next to the result.

**Gaia snapshots inside a dip** (test N6 prep, 28 Nov; [docs/gaia_dr4_n6_windows](gaia_dr4_n6_windows/README.md)):
- Gaia's look times come from ESA's forecaster GOST (one CSV upload for all stars; covers all of DR4). Checked against Gaia DR3's real snapshots: 94% of predicted looks are there and times agree to about 20 s, so expect a few predicted looks to be missing in DR4.
- Measure every case's dip schedule the same way (per-sector dip times, straight line, errors scaled up by the scatter) and carry the catalogue's schedule back too; use the larger error plus the gap between the two.
- A snapshot counts as in the dip only if it is inside it for every timing the errors allow (3 sigma, plus timing swings for triples). If the allowed range is as wide as the dip, it is *window too wide*: unmeasured, never a pass.

## Step 9. Reporting

- Recompute every number from raw output and list its source (`numbers.md`).
- In the test table, add a column saying whether a background eclipsing binary would also pass each test. Those tests aren't evidence against a blend.
- Quote list dates (`fetched_utc`) for every novelty claim, plus what the literature look-up searched and when (lesson 35). Leave out "new" while the look-up is *unmeasured*.
- Disclose the AI assistance.
- Open every report with the result, in the first sentence (it may be read aloud).
- **Hunt threads open with the topic (29 Nov 2026, Derek).** Every search run (scheduled or a dedicated thread) first posts one short plain-language message saying what kind of object it hunts, why that is interesting, and how the search works; then it works and writes again only for a survivor or the final result ([ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md) section 1b).
- No papers on the project's own initiative (27 Nov 2026): draft one only when Derek asks. Existing drafts stay as they are.
- Submission rules and the steps for sharing a Strong candidate with ExoFOP and its follow-up observers are in [SHARING.md](SHARING.md). Each case page offers a starter package (case notes, data, scores, verdict history, code links), built by `site/build.py`; drafts and `paper/` folders are never put in it.
- **Website** ([site/README.md](../site/README.md)). The project's display name is *Transit Trials* (27 Nov); since 28 Nov the repository is `derek/transit-trials` and the site is at https://derek.io/transit-trials/. A search's `site/content/runs.yaml` entry counts toward the homepage's stars-searched-per-day figure only if its first funnel label is "Stars searched" (or "Eclipsing binaries searched" / "timed"). Any archive newly used by `tools/` needs an entry in `site/content/sources.yaml` (the Data page) in the same PR, or the build fails. Case pages draw an artist's impression from the case's own numbers (`site/art.py`); give it better numbers with an `art:` block, and keep picture-only changes under `site/` so CI runs only the website tests.

- **Case media (29 Nov 2026, Derek: part of making every case).** After `site/tools/fetch_case_images.py`, every new case gets:
  1. **A TESS image movie**: `python3 site/tools/make_case_movie.py TTC-NNNN --sector S --near BTJD --period P`. Pick a deep eclipse in one of the two newest sectors with clean frames, and check it is real by looking at the poster: the change picture must show the fade on the star's own pixels, not across the whole cut-out (scattered light; Pendulum's sector 93, 29 Nov, was such a frame). The tool refuses a fade under 2% or under 5 times the frame noise.
  2. **An orbit player** for every star system (`kind: triple-star` or `eclipsing-binary`; Derek, 29 Nov 2026: "all star systems should get an animation"). Write `cases/TTC-NNNN/orbit-model/sim_inputs.yaml` (every number with its source; copy the closest example) and run `python3 site/tools/make_orbit_sim.py TTC-NNNN`. It writes `orbit-sim.json` and `orbit-model/data/best_fit_named.json`. The inputs choose:
     - the outer orbit: a light-travel-time fit (`outer: {file, key}`, TTC-0032), a Gaia DR3 orbit resized by the timing scale factor c (`outer: {gaia: ...}`, TTC-0029; c < 0 puts the pair on the other side of the orbit), or none (leave `outer` out) for a pair-only player when no third star's orbit is known (TTC-0001, TTC-0019);
     - the pair: an eclipse-shape fit (`inner: {shape: file}`, TTC-0003; its extra light from neighbours is left out, so the drawn eclipses are the pair's own) or the measured depths (`inner: {depths: [...]}`, with masses and sizes under `stars:` or from the case's `art:` block). With depths, the tool solves the pair's tilt and light split so the drawn eclipses equal TESS's, and refuses if it can't get within 0.5%.
     Two eclipsing pairs that orbit each other (`kind: quadruple-star`, 29 Nov 2026, TTC-0035) get the two-pair player instead (`site/static/quad.js`): write `cases/TTC-NNNN/quad-sim.json` with three slowly turning ellipses (pair A, pair B, the outer orbit) from a published or fitted model, as `cases/TTC-0035/scripts/make_quad_sim.py` does; the build checks it (`check_quad_sim`) and refuses an `orbit-sim.json` on such a case.
     Read the caveat on the built page: the third star's tilt (edge-on = minimum mass, unless Gaia measured it), its light share, and any typical (not measured) masses and sizes must be named as drawing choices.
  3. If either can't be made, list the case in `site/content/case-media.yaml` (`no_movie` or `no_orbit_player`) with a reason (`too-shallow`, `no-tess-pixels`, `no-orbit-data`, or `pending` with what is missing) and a note on what was checked. The site build fails on a case with neither the item nor an entry, and on an entry for a case that has since got the item.

## Tier ladder (27 Nov 2026)

Every case sits on one of five steps, top to bottom. `case.yaml` stores the key in brackets; the site shows the name and explains the ladder on its [Tiers page](https://derek.io/transit-trials/tiers/).

1. **Strong candidate** (`strong`): vetted, and the TRICERATOPS FPP is under 1.5% (the frozen `validate_below` line). Judged on the scores as computed: the mean of five or more runs, otherwise the worst run; hand-adjusted scores don't count. NFPP is reported beside it but is not part of this bar. The site build refuses a `strong` case that misses it. Assign it only from runs made with the corrected TRICERATOPS setup from the 27 Nov referee review (thread "Apply referee review fixes to our system"); none qualifies yet.
2. **Vetted** (`survives`): passed every vetting test we can run; FPP not yet under 1.5%. A vetted case may not show a failed test other than the FPP line.
3. **Weak candidate** (`weak`): a planet is still the favoured explanation, but at least one test fails or comes back with a caveat. First two: TOI-7930.02 (TIC 4206066) and TOI-7673.01 (TIC 25154148).
4. **Unconfirmed signal** (`lead`): something real is there, but we can't yet say what.
5. **Ruled out** (`convicted`): a test showed it is something else; the page must show that test.

Off the ladder: **Known system** (`established`, 29 Nov 2026, Derek, for Quartet TTC-0035). A system that professional astronomers have already measured and published, shown because it is worth seeing; we only re-check it with newer data. It is not a candidate and not our find. The build requires `origin: external` with its `sources`, and allows no failed check. Its page shows no ladder. A known star where *we* measured something new (a third star's orbit: Glare, Huddle) stays on the ladder, because that new measurement is the candidate.

Never call anything **validated**, even below both TRICERATOPS lines: validation needs peer review or a professional team. Never call a candidate a planet.

## Step 10. Committing to this repo

Several threads commit here. Right before committing, run `git pull --rebase origin main`. Commit only your own case folder or files, then push. If the push is rejected, pull with rebase again and retry. Never force-push main. Never commit files over 5 MB (note how to regenerate them instead), and never commit tokens. Run `pytest tests` first. CI notes (the website-only scope fix of PR #104, GitHub Actions minutes running out) are in [AGENTS.md](../AGENTS.md#how-changes-reach-main-auto-merge).

---

## Known issues and limits

A review of the method's statistical weak spots (one-sided scorecard, unstable false-positive probabilities, how null cutoffs are set), with proposed fixes, is in [METHOD_AUDIT.md](METHOD_AUDIT.md) (27 Nov 2026).

A search that finds nothing only means something together with how much it could have found. These are the completeness numbers measured so far (source files are in each search's `numbers.md`).

| Search | What was checked | Completeness |
| --- | --- | --- |
| Planet run 1 (M dwarfs, 20+ sectors) | known planets and candidates recovered | 52 of 58 (90%) |
| Planet run 2 (M dwarfs, 10-19 sectors) | known TOIs recovered | 12 of 24 (50%); blind above about 28 days on short-season stars |
| Planet run 3 (K dwarfs) | TOI candidates in the top 5 peaks | 68 of 102 (67%) |
| Planet run 3 gates | known planets that pass all gates | 43 of 69 (62%) |
| Single transits (Sun-like stars) | injected dips passing gates and the SES 31 cutoff | 34% at 4,000-10,000 ppm (Saturn-sized), 8% at 2,000-4,000, 0% below 2,000 |
| White dwarfs | injected transits passing all gates | 9% (0.5 Earth radii), 17% (0.8), 53% (1.2), 59% (2), 68% (4), 64% (11). The two-sector rule is the biggest loss: 132 of 600 |
| Shared toolkit (26 Nov), run-2 stars | known TOIs recovered | 16 of 24 (67%); misses explained in the [validation report](../searches/TTS-0013/REPORT.md) |
| Shared toolkit after the 26 Nov fixes, same stars | known TOIs among the search's top peaks / passing every gate | 22 of 24 / 14 of 24 (deep scorecard, `tests/scorecard_baseline_run.json`); still missed: the weaker second planets TOI-2441.02 and TOI-4572.02 |
| Shared toolkit, single dips | injected dips passing gates and cutoffs | 44% at 4,000-10,000 ppm, 31% at 2,000-4,000 ppm, 8% at 1,000-2,000 ppm |
| Circumbinary (282 binaries) | injected dips detected | 0% below 1,000 ppm, 1.5% at 1,000-2,000, 9% at 2,000-3,500, 21% at 3,500-5,000; TOI-1338 b found but not detected (23.7 vs 24.1) |
| Circumbinary, corrected clock (282 binaries) | planted planets recovered | 23 of 265 (9%); 18 of 62 (29%) for dips of 0.2% or deeper with 5+ crossings; 1 of 102 below 0.1%; TOI-1338 b recovered (30.3 vs 19.38); 3 of 9 Kepler circumbinary planets found in Kepler data |
| Gaia (DR3 sampling, preparation) | injected 1-3% transits, Sun-like stars | 23-33% reach SNR 7 (DR4-like sampling); right period in the top 10 for 30-37% |
| TTV search (346 planets) | injected timing wobbles found | 1% at 2× the timing error, 23% at 4×, 61% at 8× (median 18 min), 75% at 16×; 0 of 1,227 noise fakes passed |
| Eclipsing-binary search | | not measured; it missed at least one known long-period binary, so no completeness is claimed |
| Exocomets (8,371 A/F stars) | injected lopsided dips passing gates and the SES 52.1 cutoff | 0 of 400 (0.01-1% deep); at a bar of 28: 9 of 106 at 0.3-1%, 0 shallower |
| Crumbling planets (1,795 K dwarfs) | injected changing-depth transits (0.35-2.4 d) passing all gates | 145 of 200 (78% at 0.05-0.1% mean depth, 87% at 0.1-0.2%, 58% at 0.5-1%); 0 of 7 steady TOIs at 200-730 ppm; BD+05 4868 Ab found blind |
| Shared toolkit, Sun-like stars in the southern continuous-viewing zone (30-60 sectors) | 120 injected planets, 1.5-6 Earth radii, 1-60 d | found 74%, passed gates 30%. Short periods (< 10 d), 2.5-6 Earth radii: found 49 of 50, passed 6 (flatness check). 1.5-2.5 Earth radii beyond 10 d: 0 of 19 found ([slice 2](../searches/TTS-0017/README.md)) |
| Shared toolkit on QLP light curves, faint red dwarfs near the north ecliptic pole (T 11.4-13, 18-37 sectors) | 40 injected planets, 1-4 Earth radii, 0.5-30 d | found 30%, passed gates 28%. 2-4 Earth radii under 5 d: found 9 of 11 (8 passed); 2-4 Earth radii at 5-30 d: 2 of 11; 1-2 Earth radii: 1 of 18 ([QLP run](../searches/TTS-0019/README.md)) |
| Shared toolkit, ultra-short periods (0.2-1 d), 500 nearest K and M dwarfs | 60 injected planets, 0.7-3 Earth radii; known planets GJ 367 b, GJ 806 b | found 78%, passed gates 25% (bigger planets pass less: flatness 17, rotation 15). Both known planets found, but both fail the flatness check (3.6, 3.2 vs 3) ([USP run](../searches/TTS-0021/README.md)) |
| Shared toolkit, Sun-like and orange dwarfs in the northern continuous-viewing zone (14-43 sectors), periods to 400 d | 40 injected planets, 2-8 Earth radii, 20-300 d | found 26 of 40 (65%, 95% range 50-78%), passed gates 18 (45%, 31-60%). Beyond 100 d: found 6 of 15, passed 2 (95% range 4-38%) ([TTS-0061](../searches/TTS-0061/README.md)) |
| Doubly eclipsing systems, 63 southern continuous-viewing-zone eclipsing pairs (TTS-0075) | 60 planted box-shaped second pairs, 0.3-3% deep, 0.5-30 d, search stage only | above the upside-down cutoff: 0.3% deep 9 of 20 (26-66%), 1% 9 of 20 (26-66%), 3% 8 of 20 (22-61%); deeper is not better, mostly because the toolkit clips points more than 20x the noise below the curve |

## Known issues to fix in the shared toolkit

- **`periodic.prep` clips deep dips as wild points** (doubly eclipsing search TTS-0075, 29 Nov). Points more than 20 times the noise below the curve are dropped before the search, real and upside-down alike. That is right for planets, but a second eclipsing pair 3% deep on a bright star is clipped away: planted 3% pairs were found less often (8 of 20) than 0.3% ones (9 of 20). An option for eclipse searches needs a testing-flow PR.
- **The periodic search stops at 100-day orbits** (`periodic.search` and `vet.refine` default to `pmax=100`, and never more than two thirds of the data span). Nothing longer is ever tried, so a negative says nothing above 100 d. A fix (up to 400 d, room for three dips) with new long-period scorecard metrics is in progress (thread "Make the search see long orbits", 27 Nov); it is a testing-flow PR.
- **TRICERATOPS background-star scenarios.** A fix for the background-star part of the false-positive probability is in progress (27 Nov), and the survivors are being re-run. Until it merges, treat older FPP numbers as provisional and quote the spread over repeated runs ([METHOD_AUDIT.md](METHOD_AUDIT.md) item 3).
- **Giant-planet gates lose more than half of real hot Jupiters** (`giant_gates_v1`, 27 Nov: 24 of 60 settled giant planets kept, 49 of 60 false positives caught). Most losses are the flatness gate (20) and the second-eclipse gate (8): TESS sees a hot Jupiter's light change around its orbit and its eclipse behind the star. Next: a v2 developed on half the answer key and scored on the other half ([validation](../searches/TTS-0054/README.md)).
- **QLP light curves from sector 91 on use `DET_FLUX`**, not `KSPSAP_FLUX`; the QLP adapter in the search folders fails on them with a KeyError.
- **The flatness check (G1_oot) rejects strong short-period planets in long light curves** (G-dwarf slice 2, 26 Nov). With 30-60 sectors the folded error bars are tiny, so small leftovers count as "not flat": 37 of 88 found fake planets failed only this check. The red-noise version (`oot_chi2_red`) helps only partly. Fix before the remaining ~380 stars of that sample: a v5 gates file with a flatness test that scales with the number of transits or the dip's own SNR, calibrated on its own null and injections (needs Derek's go-ahead, as above).
- **Until the flatness fix lands, a signal that fails only G1_oot is "held for re-check", not ruled out** (29 Nov 2026, from TTS-0082 onward; written to the verdicts table as `unmeasured` with that reason from TTS-0085, `analyse.py`). It cannot pass either: it waits for the fixed test. Say in the report whether the same period also shows in the upside-down light curve (a brightness wave, not a dip).
- **`periodic.prep` can clip every point** when more than half the detrended bins are exactly 1.0 (TIC 176873028: scatter 0). It should report the star as not measured with a clear reason and the detrending should be checked.
- **The rotation gate (`G1_rot`) only checks the spin period itself.** A fast-spinning star also makes peaks at whole multiples of its spin period (TIC 219773961, spin 0.159 d: signals at exactly 4, 7, 11 and 13 times it; north-pole red dwarfs, 26 Nov). The flatness check caught them this time; before that check is relaxed (v5), add an "n × spin period" test with its own go-red test.
- **At ultra-short periods (0.2-1 d) the flatness and rotation checks reject real planets** (USP run, 26 Nov). GJ 367 b and GJ 806 b fail G1_oot by a small margin (3.6, 3.2 vs 3), and G1_rot rejected 15 of 47 found fake planets, probably because the planted dips themselves set the spin period measured from the same light curve (not yet checked). The v5 gates need both fixed and tested on these two planets before the rest of that sample is searched.
- **The toolkit reads only TESS-SPOC light curves.** About a third of faint (T 11.4-13) red dwarfs near the north ecliptic pole have none (48 of 140), but all 48 have MIT Quick-Look (QLP) light curves. The QLP run ([searches/TTS-0019](../searches/TTS-0019/README.md)) fed them in through a column-name adapter (`scripts/qlp.py`, QLP `KSPSAP_FLUX`, `QUALITY == 0`): the v4 cutoffs held on its own upside-down null and the gates passed 11 of 12 found fake planets. Move that map into `transit.data.load(source='qlp')` with a test once the search/vetting freeze ends.
- **Long orbits: one-year signals and the odd/even check** (TTS-0061, 28 Nov). Beyond 100 days, 19 of 26 new signals in the northern continuous-viewing zone failed the odd/even check first, 6 of them at 380-400 days on different stars, where the camera's view of a star repeats each year. The odd/even check also stopped 2 of the 4 long-period fake planets that were found but failed. With so few fakes this is a hint (95% ranges are wide), but the odd/even check may lose real planets with only 3-4 dips. Next: score `G1_oe` on long-period fakes and the scorecard's long TOIs, and add a "same period on many stars" check for the one-year pattern; both are testing-flow changes.
- **A shared ~99-100 day signal on unrelated stars** (G-dwarf continuous-viewing-zone slice, 26 Nov: five stars, some also SPOC TCEs). Probably an instrument effect; all failed the gates, but a cheap "same period on many stars in this sample" check would drop them earlier.
- **Exocomet (lopsided single-dip) search: fit pulsations and dip together, use 2-min/200-s data, and an orientation-free flare test** (see lessons 23 and 26). The current version (`searches/TTS-0015/`) has almost no completeness.
- **Port the crumbling-planet search's flare mask and robust noise floor into `tools/transit`** (lesson 24), and add its changing-depth class as an option of the periodic search.

- **Circumbinary search: lone strong events (tried 2026-11-28, did not help).** A single strong event on a star fills its list of peaks and hides a repeating signal. Two fixes were tested on the 282 binaries ([report](../searches/TTS-0028/capped-experiment-2026-11-28/REPORT.md)): masking the event and searching again (2 of 12 hidden planted planets uncovered, twice the run time), and capping each point's weight in the score (4 of 12, but groups of flares then pass in the upside-down run, the cutoff rises from 19.38 to 27.93 and recovery falls from 23 to 11 of 265). Neither was adopted; the code is kept as a patch file in that folder. Next idea: remove the events for what they are (subtract flares before the upside-down run; refit eclipse times per cycle so eclipses do not leak).
- **White dwarfs: one-sector stars.** 16% of white dwarfs have a single sector and can't pass the two-sector rule. Fix: split a sector into its two spacecraft orbits instead of requiring two sectors.

- **Circumbinary hunt (eclipsing binaries): eclipse removal and periodicity checks.** Re-fit each binary's period and check the eclipse-timing fit before masking eclipses (a 0.3% period error and drifting eclipses both leaked through as "dips"). Any "is it strictly periodic?" gate needs a chance-coincidence correction: without one it removed every dip of the known planet TOI-1338 b. The common-mode gate should count >3σ dips across all stars within ±0.5 d, not >5σ in the identical box. Free single-dip searching only reaches ~21% completeness at 3,500-5,000 ppm on binaries; a circumbinary transit-timing model search is needed to recover planets like TOI-1338 b.

- ~~Run 2's search is blind above about 28 days on short-baseline stars~~ **Fixed in the shared toolkit (26 Nov).** The new search adds an all-data score, keeps the whole period range, and keeps 6 peaks per score with mask-and-search-again. Known TOIs in run 2's stars: 16 of 24 found above the new cutoffs (was 12), including 32-35 d ones. The 8 still missed have catalogue SNR of about 7-11 or are second planets in the same star ([validation report](../searches/TTS-0013/REPORT.md)).
- ~~Single-dip search completeness is about 1/3 for Saturn-sized dips~~ **Improved in the shared toolkit.** Two gate bugs fixed (noise estimate and a check window that included the dip itself) and a separate cutoff for long dips: 44% for 4,000-10,000 ppm (was 40%), 31% for 2,000-4,000 ppm (was 7%). Most remaining losses are dips planted in bad data (gaps, edges, scattered light), which the gates reject on purpose.
- **The toolkit's shape test needs good photometry for faint stars.** On TIC 38699429 it cannot rule out a larger body from the standard light curve (outcome *not measured*), although the paper's own PSF photometry did. Add PSF photometry from the cutouts to `transit.fit` before relying on an automatic pass for stars fainter than about T 14.
- **The gates lose about a third of real planets** (run 3: 43 of 69 known pass). Loosen G1's out-of-transit test by using red-noise errors there too. On 1,347 settled TOI planets the full established set failed 55-57%; the single-event gate alone failed 22-24% (it fails every signal with exactly 3 transits: make its cutoff depend on the number of transits, e.g. > max(0.3, 1.5/N)), out-of-transit chi2 16%, a flux-weighted centroid shift 12%, the V-shape ratio 9% ([vetting-test study](../searches/TTS-0011/numbers.md)). Any change needs a new calibration version and Derek's go-ahead.
- **Run 1's pixel script (`pix.py`) has a variable bug** (the PSF width overwrote the sector number) and unstable error bars. Don't reuse it; use run 2's `diffcen.py` / `hostfit.py`.
- **Odd/even has little power at 30-minute cadence** (a 30% difference: 4.9σ with all data, 2.5σ with 30-minute data alone).
- ~~Most run scripts are one-offs.~~ **Fixed:** search, gates, pixels, fit, vetters, verdicts and reports are now one shared package, [`tools/transit`](../tools/transit).
- **Pixel test: centring on a faint target slid onto brighter neighbours** (found by the toolkit's known-answer run on TIC 38699429, where it wrongly put the dip on a star 59" away). Fixed: each image is now registered on all bright Gaia stars at once, and a regression test plants exactly this case. Pixel results from earlier one-off scripts used other code and are not affected.
