# Ultra-short-period planets around nearby orange and red dwarfs, slice 12 (no candidate)

**In plain words:** no new planet candidate. Some planets orbit so close to their star that a "year" lasts less
than a day. This search took the next nearest orange and red dwarf stars after slice 11 ([TTS-0143](../TTS-0143/)),
29.2 to 29.7 parsecs away (about 95 to 97 light years), and searched 210 of them for dips repeating every 0.2 to 1
day. No new signal passed every cheap vetting test, and the upside-down check let nothing through above the bar, so
the normal frozen bar was used. No known planet on these stars has an orbit inside the 0.2-1 day range, so there
was no known answer to check against here; the planted fake planets give the sensitivity instead.

The search ran on 2 December 2026 at 09:49 UTC; it stopped before vetting because Gaia catalogue look-ups kept
failing. A second hourly run (10:48 UTC) vetted the saved search output with the same scripts. Both by Claude
(model `claude-opus-5-5`) for Derek.

## What was done

| | |
|---|---|
| Sample | The first 300 rows of `../TTS-0143/data/not_yet_searched.csv` (TIC dwarfs, 2,600-5,200 K, radius < 0.9 solar, T mag < 13, closer than 40 pc, sorted by distance) were picked (`data/picked.csv`, `scripts/pick.py`; 300 rather than 400 so the run would fit its hour) |
| Searched | 210 of the 300, real and upside-down, before the search was stopped at 10:20 UTC to stay inside the hour (`data/sample.csv`). 184 have TESS-SPOC light curves; 26 returned "no light curve in the archive" (unmeasured; a few of these may be connection drops to the archive, which also failed 9 times during the search). The 90 not searched went back to the front of `data/not_yet_searched.csv` (5,558 rows) |
| Periods | 0.2-1.0 days (`pmin`/`pmax` search arguments of `transit.periodic.search`; toolkit unchanged) |
| Method | **DIPLO 0.4.0** (the pinned toolkit), the same scripts as TTS-0143 apart from the sample, the folder and the fake planets' seed (3012); frozen cheap vetting tests `calibration/periodic_gates_v8.yaml` |
| Fake planets | 40 planted (0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 3012) on stars drawn from all 300 picked; raw results in `data/inject.jsonl`. Scored by the second run with this sample's cutoff (`scripts/record_inject.py`, `data/injections.json`) |
| Known objects | No TOI on the 210 searched stars has a period inside 0.2-1 day (`data/toi_in_sample.csv` lists the 4 TOIs on the 300 picked; lists fetched as in `data/known_lists_fetched.json`) |

Search 30 minutes on 4 cores (fakes alongside for the first 6). The first run's vetting attempt (10:24 UTC) crawled
and was stopped; its partial output was not kept. The second run re-ran the vetting from scratch on the saved search
output (`scripts/triage.py run --floor 12`, real and upside-down alike): about 11 minutes on 4 cores. Both Gaia
catalogue servers the toolkit uses were refusing queries during the second run too (Heidelberg copy: "403
Forbidden"; ESA archive: a web page instead of data), but the cheap vetting tests in
`periodic_gates_v8` do not look anything up in Gaia, so they ran normally.

## What happened (numbers from `numbers.json`, `data/toi_recovery.csv`, `data/injections.json`)

1. **Noise baseline (upside-down run, same stars):** 142 upside-down peaks above score 12 were vetted. One passed
   every other test (TIC 405268030 at 0.4325 d, all-data score 12.4), but it sits below the frozen all-data bar of
   14.86, so it raises nothing. The frozen cutoffs stand (12.0 per-season, 14.86 all-data).
2. **Above the cutoff:** 34 signals on 10 stars.
   - 8 signals on 5 stars match a TOI or a NASA (SPOC) detection, among them the known planets TOI-4517.01
     (1.209 d) and TOI-5094.01 (3.337 d), both outside the period range: the vetting step re-measured each peak and
     settled on the true period.
   - 26 signals on 7 stars were new. First failures: too weak once measured properly 12, light not flat between
     dips 8, secondary eclipse 3, dips inconsistent with each other 2, odd and even dips differ 1. Three stars give
     most of them (TIC 66616322: 7, TIC 257048637: 6, TIC 257048642: 5), the pattern of busy variable stars, not
     planets.
   - **Passed every cheap test: none.**
   - **Failed only the flatness test (held, not queued):** TIC 66616322 at 0.2335 d (1,081 ppm, score 22.8). Its
     light between dips is far from flat (73 against a limit of 3), the star spins every 0.214 days (about 5 hours)
     and it gives six other signals, all failing; this is a fast-spinning, spotted star, not a near miss.
3. **Known planets:** none of the 4 TOIs on the picked stars has a period inside 0.2-1 day (`data/toi_recovery.csv`),
   so this slice has no known planet to recover in range.
4. **Fake planets (40 planted, 0.7-3 Earth radii, 0.2-1 d, `scripts/inject_run.py`, seed 3012):** 6 landed on stars
   with no light curve (not measured). Of the 34 measured, 27 were found above the cutoff (95% range 63-90%) and 19
   also passed every cheap test (39-71%), in line with slice 11's 30/36 found and 23/36 passed. Small fakes
   (0.7-1.25 Earth radii) were found 3 times out of 10; fakes of 1.25-3 Earth radii 24 out of 24. Test failures among
   found fakes: secondary eclipse 4, one season only 2, odd/even 1, flatness 1. Three more were matched below the
   cutoff.

## What a negative here means (and doesn't)

The search and tests together keep roughly half of small ultra-short-period planets around these stars (19 of 34
fakes), and few of the Earth-sized ones. The 26 stars without TESS-SPOC light curves and the 90 picked stars not
reached were not searched at all (the 90 are first in `data/not_yet_searched.csv`). No signal reached the deep tests,
so NASA's full-frame detection reports were not checked, and nothing here says NASA missed a signal.

Per-star results are in the shared verdicts table, sample `usp-kmdwarfs-s12` (run ids
`2026-12-02_usp-kmdwarfs-s12_3d235b` real, `..._c9ccba` upside-down, `..._5a45dc` fake planets).

## Suggested test improvements

none. (Five of the 8 found fakes of 2-3 Earth radii on 0.2-0.5 d orbits failed a cheap test, 3 of them the
secondary-eclipse test; 5 of 8 is a 95% range of 31-86%, too few to call a weakness. Slice 11 lost 4 found fakes to the
same test; noted here so later slices can add their counts.)

## Reproduce

```bash
cd work && mkdir run && S=../searches/TTS-0146
cp $S/data/sample.csv $S/data/toi_in_sample.csv .
for k in 0 1 2 3; do python3 $S/scripts/srch.py $k 4 & done      # run/search_*.jsonl, run/search_inv_*.jsonl
for k in 0 1 2 3; do python3 $S/scripts/inject_run.py $k 4 10 3012 & done; wait
# or, from the saved output: gunzip -c $S/data/search.jsonl.gz > run/search_0.jsonl (same for search_inv), cp $S/data/inject.jsonl run/inject_0.jsonl
python3 $S/scripts/triage.py run --floor 12
TT_MODEL=<model id> python3 $S/scripts/analyse.py run out [--record]
python3 $S/scripts/toi_recovery.py run out/toi_recovery.csv
TT_MODEL=<model id> NUMBERS=out/numbers.json python3 $S/scripts/record_inject.py run out/injections.json [--record]
```
