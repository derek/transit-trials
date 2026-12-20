# Why NASA leftovers batches found so few fake planets (diagnosis, 3 December 2026)

**In plain words:** the low numbers had three causes, and only the third is a weakness of the toolkit. (1) Half of
the planted fake planets were too faint for any search to find on these stars: the old fakes were 1-4 Earth radii,
and on a faint Sun-sized star that is a dip smaller than the light curve's own flicker. (2) A third of the fakes
went onto stars that have no measured size (giant stars, hot stars, white dwarfs), where NASA's report simply assumed
the Sun; there the fakes were the wrong size, and the toolkit's cleaning also ate about a third of each dip.
(3) Even with fair fakes, sized to be clearly visible on each star (7-30 times the noise), the toolkit found only
**17 of 42 (27-56%)** on the leftover stars that do have a size, against **19 of 20 (76-99%)** on the quiet red
dwarfs of the hourly red-dwarf hunts. The stars in this pool were picked *because* NASA saw something in them, so many
are restless (spots, pulsations, eclipses); the misses sit on stars whose light wanders on the hours-long scale of a
transit. That is the same family of weakness as TOI-173.01 and the young stars: cleaning does not remove that slow wander,
so small dips drown in it. Fixing it is a toolkit (DIPLO) science change with the deep scorecard.

Run 3 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for Derek, thread "Fix weak fake-planet recovery in
leftovers". DIPLO 0.4.0 (pinned), cutoffs `calibration/periodic_gates_v8.yaml` (12.0 per-season, 14.86 all-data).
Nothing about how a signal is found or judged was changed.

## What was measured (numbers recomputed from the files in `data/`)

**1. The saved fakes, rebuilt.** All 160 fakes of batches 1-4 (TTS-0137, 0145, 0149, 0154: `data/inject.jsonl` in
each) were planted again on the same light curves with the same numbers (`scripts/diag.py`,
`data/rebuilt_batch_fakes.jsonl`), and for each we measured the dip's expected signal-to-noise (SNR) in the cleaned
light curve, how much of the dip survived cleaning, and the search score at the planted period. The same was done for
the 50 fakes of the red-dwarf hunts TTS-0116, 0128, 0141, 0144 and 0147 as a control
(`data/rebuilt_reddwarf_fakes.jsonl`).

| | Leftovers (160) | Red dwarfs (50) |
|---|---|---|
| Median planted dip | 385 ppm | 1,921 ppm |
| Median noise per 15 minutes | 680 ppm | 1,222 ppm |
| Fakes under SNR 7 (unfindable by any search) | 80 (50%) | 3 (6%) |
| Score above the cutoff, all fakes | 48 (23-38%) | 45 (79-96%) |
| Score above the cutoff, fakes at SNR 10 or more | 39 of 60 (52-76%) | 45 of 45 (92-100%) |
| Share of each dip left after cleaning (median, SNR 10+) | 0.81 | 0.93 |

The rebuild agrees with the batches' own counts (41 found in the four READMEs, 48 here; the rebuild scores the
planted period directly rather than through the six-peak list). Other suspects measured and found small:
planted period longer than the search can try (5 of 160), fewer than 3 dips in the data (13 of 160), score above the
cutoff but the period pushed out of the six peak slots by stronger signals (7 of 160).

**2. Stars without a size.** 21 of the 62 stars that received fakes have no radius in the TIC (NASA's report then
says `provenance="Solar"`), and 6 more are larger than 1.5 Suns. On those, at SNR 10+, the toolkit found 17 of 33
(35-67%) and the median dip left after cleaning was 0.68 (55% of fakes lost more than 30%). On sized stars up to 1.5
Suns: 22 of 27 (63-92%), 0.90 left (7% lost more than 30%). One example: TIC 300244770, an M giant (T = 5.2, no TIC
radius): fakes at SNR 37-157 kept only 30-50% of their dip and scored 3-7, far below the cutoff.

**3. Fair fakes on the stars that stay.** `tools/snr_fakes.py` (new) sizes each fake so its dip is 7-30 times the
noise of that star's cleaned light curve, period 0.5-30 days (never longer than the search can try), on stars with a
TIC radius. 42 were planted on the 34 leftover stars that the new star rules keep (`data/kept_tics.txt`) and 20 on 40
stars of the red-dwarf hunts (`data/control_tics.txt`), searched and tested exactly like the batches
(`scripts/val.py`):

| | Leftover stars kept by the new rules | Red-dwarf control |
|---|---|---|
| Found (above the cutoff) | 17 / 42 (27-56%) | 19 / 20 (76-99%) |
| Found and passed every cheap test | 12 / 42 (17-44%) | 17 / 20 (64-95%) |
| Found, SNR under 12 | 1 / 12 | 6 / 7 |
| Found, SNR 12 or more | 16 / 30 | 13 / 13 |
| Misses that were among the peaks (below the cutoff) | 4 / 25 | 0 / 1 |

Most misses never reached the peak list: the score at the planted period is low, not crowded out. The stars' noise
on the 4-hour scale of a transit is 1.48 times what white noise would give for missed fakes and 1.26 for found ones
(red dwarfs: 1.1; `data/star_noise.jsonl`); with SNR divided by that factor, leftovers found 13 of 17 above 12 and
2 of 15 at 8-12 (the control found all 12 with a measured factor). This points to slow stellar wander that cleaning
leaves in, but is not proven: the factor is only measured on part of the stars and the numbers are small.

## What changed (selection and measurement only)

- `tools/nasa_leftovers.py screen` now skips a star when NASA's report has no star radius (`provenance="Solar"`), when
  the star is larger than 1.5 Suns, or when its strongest NASA signal is over 6 Earth radii (an eclipse). On the
  66 stars batches 1-4 searched it keeps 34 (skips 22 unsized, 6 large, 4 eclipses; `data/screen_check.json`).
  TIC 38699429's star, an M dwarf with a TIC radius, would be kept, and so would the open lead TIC 178534327. To keep about
  13 stars a batch, a batch now takes 600 pool rows instead of 400.
- `tools/snr_fakes.py`: fakes sized to each star's noise, as described above, with a run and a summary command.
  A batch reports this found fraction next to the old 1-4 Earth-radius one, never instead of it.

## What it means for the batches

With fair fakes the toolkit finds well under half of clearly visible planets on these stars, so a clean batch is still
weak evidence. The fix that would help is in DIPLO (cleaning or noise estimate on restless stars), the third time this
weakness shows up (young stars TTS-0077/0087, TOI-173.01 TTC-0039, now here); it needs its own release and deep scorecard.
Until then the batches stay paused unless Derek chooses to run them with the honest, low sensitivity stated.
