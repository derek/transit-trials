# TTS-0207: TESS check of sixteen more Gaia transit candidates that are on no NASA list (ledger line B28o)

**Result: no planet candidate. One unconfirmed signal, TIC 331695337, passes every cheap test and the expensive tests that
could run, but the pixel test could not be measured, so it stays an unconfirmed signal.** All 16 stars were measured and 6 dip
at Gaia's period (6 of 16, 95% range 18-61%). TIC 331695337 (Gaia-TROI-00902) dips by about 1,550 ppm every 1.7864 days,
on no NASA or other list we checked. Two more (TIC 431909928 and 125604205) are clean dips but giant-sized (12 and 18 Earth
radii), so they are leads, never passes. The other three fail cheap tests or look like star pairs or a varying star. Two stars
that did not meet the dip rule show Gaia's period (or half of it) in the search: one is already on a published list.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README), which leaves 160. This run takes rows 127-142 of that list sorted by brightness
(Gaia G 14.24 to 14.42, `data/rows127_142.csv`; `scripts/s00_rows.py` rebuilds the list and checks that rows 111-126 match
TTS-0205 exactly). None had been checked before (`data/shortlist.csv`). An earlier run on this ledger line (11:42 UTC) stopped
without saving results; this run started it again from scratch.

## What was done (`scripts/`, `data/`)
Scripts are copies of TTS-0205's, DIPLO 0.8.0 (the pinned version) and its frozen tests, unchanged (`periodic_gates_v10`
cheap tests, `periodic_gates_v8` mask for the search, `deep_tests_v9` expensive tests).
1. TIC match by position (15 arcsec, Gaia G within 0.5 mag): 16 of 16 matched (`data/sample.csv`), TIC 8.2 from VizieR's
   Harvard copy (`IV/39/tic82`), the same release MAST serves. All 16 were observed by TESS (2 to 26 sectors).
2. **Light curves.** Only TIC 451078748 has an MIT QLP light curve. For the other 15 no QLP or TESS-SPOC file exists (these
   stars, TESS magnitude 13.6-13.9, are fainter than those pipelines' usual limit), so, as in TTS-0205, the light curves come
   from **full-frame image cutouts from MAST TESScut** (15x15 pixels, the last 2-4 sectors each), with a simple 3x3-pixel
   aperture (`scripts/s01a_sectors.py` picks the sectors, `scripts/s01b_tesscut.py` makes the curves; not corrected for
   crowding). The curves (14 MB) are kept outside the repository in the project folder
   (`hourly-searches/outputs/TTS-0207/tesscut_lc/`); the two scripts with `data/tesscut_sectors.json` remake them.
3. DIPLO periodic search, 0.4-15 d, **real and upside down**, plus **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d)
   (`data/search.jsonl`).
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`). The rule for "dips at Gaia's period", unchanged since TTS-0198: fold
   signal-to-noise at least 7 and more than twice the upside-down fold.
5. For the 6 stars that dip: DIPLO's cheap tests (`data/gates_v10.json`, `logs/s05.log`), a hand odd/even and half-cycle check
   (`logs/s07.log`), NASA's and other published lists (`transit.known`, and NASA's TESS-SPOC full-frame detection reports
   read at MAST: none exists for any of them), the TESS Ten Thousand and SuperWASP eclipsing-pair lists and VSX
   (`data/lists.json`, VizieR Harvard copy).
6. For the one star that passed every cheap test: DIPLO's pixel test (`logs/s10_331695337.log`, retried with the light curve's
   own sectors in `scripts/s10b_pixel_sectors.py`), DIPLO's expensive tests with TRICERATOPS (`data/deep_331695337.jsonl`,
   `logs/s11_331695337.log`) and the literature look-up (`literature/TIC331695337/`).
Verdicts rows: run `gaia-dr4-troi-unlisted-rows127-142` in the shared verdicts table (`scripts/s08_verdicts.py`).

## What we found (`data/numbers.json`, `data/fold.csv`, `logs/s05.log`, `logs/s07.log`)
| Gaia candidate (TIC) | Gaia period | Light curve | Fold at Gaia period, real / upside down (S/N) | Planted fake found | Outcome |
| --- | --- | --- | --- | --- | --- |
| 01136 (451078748) | 2.116 d | QLP | 3.4 / 2.6 | no | no dip |
| 01150 (358681723) | 3.194 d | TESScut | **11.7 / 3.1** | no | ~6,000 ppm; fails flatness outside the dip (3.6 vs 3), seasons, and size (12.3) |
| 01058 (249236416) | 0.859 d | TESScut | 3.0 / 2.3 | yes | no dip |
| 01209 (431909928) | 3.958 d | TESScut | **29.4 / 3.3** | no | ~1.1%, fails only size (12.2 Earth radii): giant-sized lead |
| 00848 (238821502) | 5.120 d | TESScut | 3.5 / 2.6 | no | no dip |
| 00941 (343439709) | 6.066 d | TESScut | 3.1 / 2.5 | yes | no dip |
| 00909 (125604205) | 2.416 d | TESScut | **21.8 / 2.4** | no | ~1.0%, fails only size (17.7 Earth radii): giant-sized lead |
| 00853 (470889000) | 2.235 d | TESScut | **19.7 / 2.1** | no | ~5,200 ppm; the search prefers half the period, where it fails the second-dip test: pair-like |
| 00957 (310833404) | 2.450 d | TESScut | 3.8 / 4.0 | no | no dip |
| **00902 (331695337)** | 1.786 d | TESScut | **17.0 / 3.3** | yes | **passes every cheap test** |
| 00842 (203009377) | 2.895 d | TESScut | **8.8 / 1.7** | no | the same "dip" appears at every phase: the star's brightness varies |
| 01185 (53688743) | 3.803 d | TESScut | 2.2 / 5.4 | no | no dip |
| 00896 (160551250) | 0.848 d | TESScut | 1.8 / 1.2 | no | no dip |
| 01226 (363521978) | 9.041 d | TESScut | 4.3 / 0.1 | no | below the rule; search finds 4.52 d (half Gaia's), already on a published list (4.5168 d) |
| 01192 (192311174) | 1.143 d | TESScut | 8.2 / 4.2 | yes | below the rule (not twice upside down), though the search peaks at Gaia's period |
| 01141 (147029222) | 1.855 d | TESScut | 0.0 / 0.0 | no | no dip |

- **TIC 331695337 (Gaia-TROI-00902), 1.78636 days: unconfirmed signal.** A dip of about 1,550 ppm (odd 1,540 +- 110, even
  1,560 +- 100 ppm, 0.1 sigma apart), 53 dips in the 4 sectors used (15, 41, 55, 82), no dip half a cycle later (0 +- 75 ppm).
  DIPLO's search finds the same period on its own (1.7864 d, SDE 27.1, against Gaia's 1.78635 d) and every frozen v10 cheap
  test passes. Star: TIC radius 1.66 solar, 6,280 K, so the dip implies a body of about 7 Earth radii if all the light in the
  aperture is the target's. Expensive tests (`data/deep_331695337.jsonl`): the dip's shape agrees with the star's density
  (pass), LEO-Vetter passes, and the hold-out check sees it again in both halves of the data (recorded only). The test that
  would rule out a large body from the dip's shape is **not measured** (light curve too noisy). Gaia shows no sign of a
  companion or a blended neighbour (RUWE 1.03, no orbit, no eclipsing neighbour within 2 arcmin).
- **Pixel test not measured.** DIPLO's pixel test could not line up the TESS cutout images with Gaia's star positions in any
  of the 4 sectors (the images themselves are fine: 870-10,900 good frames each). So which star in the 21-arcsecond TESS
  pixels makes the dip is not known; a fainter neighbour could make it. Not measured is never a pass.
- **TRICERATOPS: not measured.** DIPLO started it after the other expensive tests, but the container stopped the process for
  running out of memory (about 14 GB in use, about 14:05 UTC; `logs/s11_331695337.log` ends without a result). Not measured is never a
  pass; a follow-up run is queued.
- **Literature** (`literature/TIC331695337/literature_lookup.json`, 13:55 UTC): no paper points at the star, no VSX entry, 37
  catalogue rows that are ordinary survey entries; SIMBAD did not answer (Harvard copy timed out, Strasbourg copy HTTP 404),
  so the name and reference look-up is not measured. Nothing found is not proof the signal is new.
- **Planted fakes:** found in 4 of 16 stars (25%, 95% range 10-49%). So "no dip" on the quiet stars is a weak negative.
- **Counts for lead H-0194.** 6 of 16 measured stars dip at Gaia's period (95% range 18-61%). With the running count (23 of 107
  after TTS-0205) that is 29 of 123 measured unlisted stars (24%, 95% range 17-32%).

## Hunch
Hunch: none this run beyond lead H-0205 (stars measured only from our own cutouts dip more often), which this run adds to
rather than repeats: all 6 stars that dip here are cutout-only stars (6 of 15), and the one QLP star does not dip. That is an
observation for the H-0205 test, not a test of it, because the cutout photometry differs.

## Suggested test improvements
- **Pixel test on cutout-only stars (hunch).** DIPLO's pixel test (`pixels.run`, deep_tests_v9) returned "no sector with
  in-transit cutout data" for TIC 331695337 in all 4 sectors although each sector's images pass the in-transit and
  quality checks (checked by hand in this run); the failure comes after that, in the image-to-Gaia alignment or an error
  that the sector loop skips without saying why. 1 star of 1 tried here; TTS-0205's three cutout-only signals did not reach the pixel test, so the rate is
  unknown. Cost of the obvious fix (say why the alignment failed, and try it on a larger cutout) is a DIPLO change and a
  scorecard run; it would change no verdict, only turn "not measured" into a measurement. Sureness: hunch (one star).
- **TRICERATOPS memory on cutout-only stars (hunch).** The TRICERATOPS step for TIC 331695337 was stopped by the container
  at about 14 GB of memory (kernel log: "Memory cgroup out of memory: Killed process ... python ... anon-rss 13959496 kB").
  This star's light curve has about 8,200 points (one of its 4 sectors at 200-second cadence). 1 run of 1; whether it is the light curve,
  the neighbour list or the cloud container's limit is not known. No verdict changes; it costs a measurement.

## Follow-up queued (ledger)
TIC 331695337: pixel host test (find why the alignment fails, or use a larger cutout), and TRICERATOPS (stopped here for running out of memory; try with more memory or fewer points).
TIC 431909928 and 125604205: giant-sized leads, pixel test and expensive tests when time allows. Flag the project lead only
if one survives.

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026). TIC 8.2 from VizieR's Harvard copy
(`IV/39/tic82`); TESS sectors and full-frame cutouts from MAST TESScut through the shared cache; the one MIT QLP light curve via
the shared cache; TOI, CTOI, TCE, T16 and NASA archive lists from DIPLO's saved copies; NASA's TESS-SPOC full-frame reports
from MAST (6 Dec). Pair lists and VSX via VizieR (Harvard copy). DIPLO 0.8.0 in a fresh virtual environment. The topic intro
and this README were written by hand: the Platform credit refused with "API usage limits reached, access returns 1 Jan 2027"
(13:41 UTC).
