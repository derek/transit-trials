# Prediction written before looking at TESS sectors 61 and 89 (TIC 144818726)

Written 2026-12-07 about 08:55 UTC, before any light curve of sectors 61 or 89 was made or looked at. Those two sectors
have TESS images of the star but no TESS-SPOC or QLP light curve, so the search (s03) never saw them.

What is known at this point: one dip at BTJD 2287.857 (sector 36), 0.94% deep, about 4.1 hours long, flat-bottomed.
Gaia DR4 lists a 75.68 +- 0.16 day orbit for this star (catalogue row); our own fit to Gaia's per-pass positions gives
75.80 +- 0.09 days (free shape) and 75.86 days (circular).

**If the dip is the Gaia companion crossing the star, it repeats every Gaia period:**

| Turn | Predicted mid-time (BTJD), P = 75.68 to 75.86 d | Window searched (prediction +- 2 x Gaia period error x turns) | Sector |
| --- | --- | --- | --- |
| +9 | 2969.0 to 2970.6 | 2966.1 to 2973.5 | 61 |
| +19 | 3725.8 to 3729.2 | 3719.7 to 3735.3 | 89 |

Held up if: a dip about 0.9% deep and 3 to 5 hours long sits inside the window in each sector that has good data there.
Did not hold up if: good data cover a whole window and show no such dip. Data missing in part of a window = not measured
for that part. A dip elsewhere in the sector does not count.

## Outcome (added after looking, 2026-12-07 about 09:20 UTC; the text above is unchanged)
**Not measured.** TESScut lists sectors 61 and 89 for this position, but in both the star sits just off the imaging area of
the chip: the cut-outs hold only non-imaging columns (no starlight) around the star's position (`scripts/s11`). No light
curve can be made, so the prediction was neither held up nor refuted by TESS. Gaia's own brightness readings, looked at
afterwards, show a dip 17 turns before the TESS one (README).
