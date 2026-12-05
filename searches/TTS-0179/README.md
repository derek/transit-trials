# TTS-0179: Do Gaia's brown-dwarf and giant-planet companions pass in front of their stars? Part 3: the last 30 stars, from TESS full-frame pictures (clean negative)

**Result:** No transit was found, and almost none could have been: 11 of the 30 stars were never in TESS's view, and the
19 that were give an expected 0.04 transits in total. No dip passed the quality tests and beat the upside-down bar. This is
a clean negative that says very little about any one star.

**In plain words:** Gaia measures tiny wobbles in a star caused by an unseen companion (mostly brown dwarfs, "failed
stars" of 13-80 Jupiter masses, and some giant planets). If the orbit is lined up edge-on, the companion crosses the star
and dims it for hours. [TTS-0042](../TTS-0042/) checked 241 of the 512 stars of its sample in NASA's TESS-SPOC light curves,
and [TTS-0155](../TTS-0155/) 241 more in MIT's QLP light curves. 30 stars had neither (28 no QLP file, 2 with no usable
sector). This run builds light curves for them from TESS's full-frame pictures (TESScut), which every star in a TESS
sector has, and finishes the list (Gaia ledger line B26, with B9 slice 1 = TTS-0155).

## What was searched

| | |
|---|---|
| Sample | The 30 stars with `error` rows in `searches/TTS-0155/data/search.jsonl.gz` (no QLP light curve). Gaia DR4 transit windows are TTS-0155's (`data/windows.csv`, 25 stars have windows; 5 have no DR4 orbit) |
| Light curves | MAST TESScut 15x15-pixel cutouts through the shared cache (`lccache.tesscut`), sector list from `lccache.sectors_observed`. Simple 3x3-pixel aperture around the brightest central pixel, background from the faintest far pixels, `QUALITY == 0` only (`scripts/s01_tesscut.py`; the recipe of [TTS-0052](../TTS-0052/)). Not corrected for crowding. **19 stars measured (139 sectors)** |
| Not measured | **11 stars** are not in any TESS sector. Checked against a second source: lccache's list and MAST's own TESScut sector service (`astroquery Tesscut.get_sectors`) both said "not in any TESS sector" for the three stars tried (TIC 462273781, 154705482, 2061997). They stay *unmeasured*, never a pass |
| Method | As TTS-0155: DIPLO 0.5.0 single-dip search on each whole light curve, real and upside-down, frozen `calibration/single_transit_gates_v4.yaml` quality gates (C0, C2-C10), strength cutoff from the upside-down run (`sgates.ses_cutoffs`), then: does a dip fall inside a DR4-predicted window? No cutoff or test was changed |
| Verdicts table | `search.screened` and `search.ses` per star, real (`2026-12-05_gaia-dr4-lowmass-companions-tesscut-s2_2e3ec2`) and upside-down (`..._1e46bb`); the 11 stars are `unmeasured` |

## What happened (numbers from `numbers.json`)

1. **Dips found:** 120 real and 128 upside-down dips with strength above 5. Most sit at data-gap edges (77 of the real ones
   fail C2) or have the wrong shape (C5 26). **1 real and 3 upside-down dips pass every quality gate.**
2. **The bar:** 15.0 for dips under 6 hours (the frozen floor) and 10.16 for longer ones (the strongest upside-down dip that
   passed the gates, a 6-hour wiggle on TIC 337298125, a very faint star whose light curve is mostly noise). **No real dip
   beats it.** The one real dip that passed the gates, TIC 265174375 (8 h, strength 7.96, 0.6% deep, inside a predicted window
   but 69 days from its centre where the window is +/-137 days) is under the bar; one upside-down dip also passed and fell
   in a window, so that overlap is chance.
3. **How much could this see?** Fake Jupiter-size and Saturn-size dips planted in every measured light curve
   (`data/inject.jsonl`): found and passed every gate: **Jupiter-size 8 of 19 (95% range 23-64%)**, **Saturn-size 3 of 19
   (6-38%)**. Expected transits in the data from each star's DR4 tilt: **0.043** (0.011 with random tilts); almost all of
   it (0.041) from TIC 230380895, which has 41 sectors and a DR4 tilt of 86.9 +/- 2.6 degrees (`scripts/s06_expect.py`).
   Windows with data at their centre: 7, on 4 stars; none shows a dip that passes.

## What a negative here means (and doesn't)

No transit of a Gaia low-mass companion is visible in the full-frame light curves of 19 of these 30 stars. With 19 stars,
mostly faint, and few sectors each, this was never likely to find one. It closes the list: of TTS-0042's 512 stars, 501 now have a TESS search (241 + 241 + 19) and 11 were never observed by TESS.

## Data sources

Gaia DR4 windows: [TTS-0155](../TTS-0155/) (ESA DR4 bulk Parquet files). TESS: MAST TESScut via the shared cache.
No archive was down in this run. Write-up drafted by hand (no Platform call).

## Hunch

Hunch, not a finding: 11 of the 30 leftover stars were never in any TESS sector, so no better light curve source could
have rescued them; the remaining leftovers were just too faint or too crowded for the standard pipelines. Test: count
`sectors_observed` for the other 482 measured stars to see how rare unobserved hosts are (`data/sectors.json` has this
run's 30).

## Suggested test improvements

None.
