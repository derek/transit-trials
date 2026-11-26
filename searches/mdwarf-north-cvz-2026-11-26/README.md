# Planets around faint red dwarfs near the north ecliptic pole (clean negative)

**In plain words:** TESS watches the patch of sky around the north ecliptic pole almost all the time, so
stars there have hundreds of days of data. Planet run 1 already searched the brighter red (M) dwarfs in that
patch. This run took the 140 red dwarfs within 10° of the pole that had **never** been searched by any of our
repeating-dip searches (they are fainter, T mag 11.4-13). 92 of them have TESS light curves; the other 48 have
none in the archive yet. In the 92, every strong signal was either already known to NASA or failed the cheap
light-curve checks, almost all because the star itself is spotted and spinning. **No new planet candidate.**

Run 26 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | TIC dwarfs, 2,600-3,900 K, radius < 0.7 solar, T mag < 13, within 10° of the north ecliptic pole (RA 270°, Dec +66.56°): 504 stars (`data/tic_raw.csv`, `scripts/sample.py`) |
| Overlap with other runs | verdicts table: 348 of the 504 were searched in planet run 1 (M dwarfs, 20+ sectors), 13 in planet run 2, 3 in the K-dwarf run (`data/already_searched_run1_run2.csv`). Only the other **140** were searched here (`data/not_yet_searched.csv`) |
| Searched | 92 stars with TESS-SPOC full-frame light curves (T mag 9.5-13.0, 1.7°-10° from the pole). 48 stars have no TESS-SPOC light curve (`data/no_spoc_lightcurve.csv`), recorded as `unmeasured` |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`) |
| Method | shared toolkit `tools/transit`, periods 0.5-100 days; gates `calibration/periodic_gates_v4.yaml` (unchanged) |
| Known-object lists | TOI list fetched 2026-11-26T02:34:21Z, CTOI list 2026-11-26T02:34:22Z; SPOC TCEs from the cache; period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json` and `data/toi_recovery.csv`)

1. **Noise baseline (upside-down null, same 92 stars):** 54 upside-down peaks above SDE 12 were vetted; none
   passed every other gate, so the frozen cutoffs (SDE 12.0 per season, 14.86 all data) stand.
2. **Above the cutoff:** 56 signals on 16 stars.
   - 25 signals on 7 stars match a SPOC TCE (NASA's pipeline already flagged them).
   - 31 signals on 13 stars were new. **0 passed the cheap gates.** First failures: light not flat between
     dips 15, odd/even difference 7, secondary eclipse 5, one event carrying the signal 3, too weak in some
     seasons 1.
3. **Why they fail:** most of the strong new signals are the stars' own rotation. Spots on a spinning red dwarf
   make the brightness rise and fall once per turn, and the search picks that up as a "dip":
   - TIC 406855037 (3.90 d), TIC 198238736 (2.11 d), TIC 198412270 (0.96 d), TIC 229786901 (1.33 d): the period
     equals the star's measured rotation period (rotation gate `G1_rot` fails), and the light between "dips" is
     far from flat.
   - TIC 219773961 spins every 3.8 hours (0.159 d). Its signals at 0.636, 1.114, 1.750 and 2.068 days are exactly
     4, 7, 11 and 13 times that spin period. The rotation gate only checks the spin period itself, not whole
     multiples of it, so the two signals not already flagged by NASA (1.75 d and 2.07 d, about 110 ppm) failed
     only the flatness check (red-noise version 35 and 27 against a cutoff of 3). They are rotation, not planets.
   - TIC 459985664 (0.659 d): within 0.1% of its spin period (0.6595 d) and not flat (red-noise version 9.0).
   - Long periods near 70-100 days (TIC 219822564, 356016151, 367836343, 376867469) are again the ~100-day
     instrument signal seen in other continuous-viewing-zone runs; all failed the gates (one event carrying the signal, odd/even difference, or not flat).
   - TIC 233060434 (9.08 d, 34% deep) and TIC 353807511 (0.74 / 1.48 d, secondary eclipse) are eclipsing pairs of
     stars, not planets.
4. **Known candidate:** the 140 stars hold one TESS candidate, TOI-5711.01 (16.3 d, 1,120 ppm, TIC 441804533). It
   was found at the right period (SDE 29.3) and matched as known.

## What a negative here means (and doesn't)

No strong, clean, new repeating dip below 100 days in these 92 stars' TESS data. No fake planets were planted
this hour (time box), so there is no completeness figure for this sample; the one known candidate was recovered.
The flatness check is known to reject strong short-period planets in long light curves (G-dwarf slice 2,
26 Nov); here every signal it rejected also failed the rotation check or is a whole multiple of the spin period,
so the negative does not hinge on that weakness. The 48 stars without TESS-SPOC light curves were not searched.

Per-star results are in the shared verdicts table, sample `mdwarfs-north-cvz-faint` (run ids
`2026-11-26_mdwarfs-north-cvz-faint_60d900` real, `..._14012c` upside-down).

## Things this run learned

- **Rotation harmonics slip past the rotation gate.** `G1_rot` compares the signal period with the spin period
  only; a fast rotator also produces peaks at whole multiples of its spin (TIC 219773961: 4, 7, 11, 13 ×). Here
  the flatness check caught them, but once that check is relaxed (planned v5) a "period is n × spin period"
  check will be needed. Logged for the regression-gate scorecard; no gate was changed in this run.
- **About a third of faint northern-pole red dwarfs have no TESS-SPOC light curve.** Searching them needs QLP
  light curves or our own photometry from TESScut cutouts (queued).

## Files

| Path | What |
|---|---|
| `scripts/sample.py` | the 504-star TIC sample |
| `scripts/prefetch.py`, `scripts/srch.py` | download and search (real and upside-down per star; run as `srch.py K 4` for K = 0-3 in `data/`) |
| `scripts/triage.py` | vet every peak above SDE 12 with the v4 gates (`triage.py run --floor 12`) |
| `scripts/analyse.py` | cutoffs, funnel, `numbers.json`, verdict rows |
| `scripts/toi_recovery.py` | was the known TOI found |
| `data/*.jsonl.gz` | raw search and vetting output (real and upside-down) |
| `provenance.json` | code version, inputs, cutoff file, packages |

Light curves are not committed; `scripts/prefetch.py` downloads them again through the shared cache.
