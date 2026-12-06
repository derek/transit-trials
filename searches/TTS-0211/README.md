# TTS-0211: Hunch test H-0180: do fainter Gaia edge-on stars dip in TESS more often?

**Result:** The hunch did not hold up. Pooled over all nine edge-on slices (1,189 measured stars), the brightest stars
dip at Gaia's period most often, not least: 94 of 410 under Gaia G 12.0 (23%, 95% range 19-27%) against 6 of 38 at
G 14.0 and fainter (16%, 7-30%). The ranges overlap and the direction is the opposite of the hunch. No planet
candidate; this run searched no light curves, it only re-counted saved results.

**In plain words:** Gaia's DR4 catalogue lists stars whose wobble shows an orbiting companion on a nearly edge-on
orbit, so the companion might also pass in front of its star and make TESS see a dip. Nine earlier hunts
([TTS-0152](../TTS-0152/) to [TTS-0180](../TTS-0180/)) checked 1,280 of these stars. TTS-0180 noticed that in its own
205 stars the fainter ones dipped more often (13%, 15%, 23% over three brightness bins) and guessed this might hold
for the whole list. This run pooled all nine hunts and counted again.

## Rule written before the numbers (16:50 UTC, 6 Dec 2026)
- **Sample:** every star in the Gaia DR4 edge-on orbit slices that were searched for TESS dips at Gaia's period:
  TTS-0152 (slice 1), 0169, 0170, 0172, 0173, 0174, 0175, 0176, and the QLP re-run TTS-0180. A star measured in
  TTS-0180 takes that result in place of its "unmeasured" row in slices 2-5. Each star counts once.
- **Dips at Gaia's period:** a measured star whose `cls` in its slice's `data/stars.csv` is anything other than
  "no dips at Gaia period" (lead, known eclipsing binary, known to NASA, light from a known variable nearby). This is
  the same count the slices quoted (TTS-0180: 34 = 28 + 5 + 1). Unmeasured stars are left out, never counted as no dip.
- **Bins (Gaia G):** under 12.0, 12.0-12.5, 12.5-13.0, 13.0-13.5, 13.5-14.0, 14.0 and fainter (the hunch's own edges,
  carried on in half-magnitude steps). Brightest bin = under 12.0, faintest = 14.0 and fainter.
- **Held up if** (copied from the ledger line): the pooled brightest and faintest bins differ with non-overlapping 95%
  Wilson ranges, in the direction of the hunch (faint share higher). Otherwise it did not hold up; if a bin has fewer
  than 20 measured stars the result is inconclusive.

## What was done

| | |
|---|---|
| Sample | `data/stars.csv` of TTS-0152, 0169, 0170, 0172, 0173, 0174, 0175, 0176 and 0180: 1,485 rows. 192 stars first unmeasured in slices 2-5 and measured in the QLP re-run TTS-0180 take that result; 13 stars unmeasured in both count once. **1,280 stars, 1,189 measured, 91 unmeasured** |
| Data | Saved slice results only; no archive was called, so no outage could affect it |
| Count | `scripts/pool.py` (run from the repository root); 95% ranges by the Wilson method; output `data/bins.csv`, `data/numbers.json`, per-star table `data/pooled_stars.csv` |
| Check | The rule reproduces TTS-0180's own counts (34 dips = 28 leads + 5 known pairs + 1 neighbour's light) and TTS-0176's 9 of 103 |

## Hunch follow-up

**H-0180 (from TTS-0180): did not hold up.** Numbers from `data/bins.csv` (all slices):

| Gaia G | Stars | Measured | Dip at Gaia's period | Share | 95% range |
|---|---|---|---|---|---|
| under 12.0 | 437 | 410 | 94 | 23% | 19-27% |
| 12.0-12.5 | 189 | 187 | 38 | 20% | 15-27% |
| 12.5-13.0 | 241 | 238 | 45 | 19% | 14-24% |
| 13.0-13.5 | 176 | 174 | 28 | 16% | 11-22% |
| 13.5-14.0 | 145 | 142 | 15 | 11% | 7-17% |
| 14.0 and fainter | 92 | 38 | 6 | 16% | 7-30% |

The share falls steadily from 23% to 11% down to G 14.0, which is what one expects if TESS simply sees fewer of the
real eclipses on fainter, noisier stars (the Gaia transit-candidate hunts found only 3-4 of 12-13 planted fakes at
G 13.4-14.9, TTS-0203 to 0208). The faintest bin bounces back to 16%, but 54 of its 92 stars could not be measured
(no MIT QLP light curve), so it rests on only 38 stars. TTS-0180's rise came from a small set that was not a fair
sample: its 205 stars were the ones earlier slices could not measure.

One more pattern, not part of the test: the brightness split also mixes two light-curve sources. Slices 1-5
(TTS-0152 to 0173) searched only NASA's TESS-SPOC light curves and held only stars brighter than G 13.0; the re-run
TTS-0180 searched MIT's QLP curves for the stars those slices could not measure. Among stars brighter than G 12.0,
88 of 363 dipped on SPOC curves (24%, 20-29%) and 6 of 47 on QLP curves in TTS-0180 (13%, 6-25%); all 47 bright
stars of slices 6-8 and the re-run come from TTS-0180. The ranges overlap, and these are different stars, so this is
only a hunch (below).

## Hunch

Hunch, not a finding: MIT's QLP light curves may miss some eclipses that NASA's TESS-SPOC curves show for the same
bright stars. Among stars brighter than G 12.0, slices 1-5 (SPOC curves only) found a dip at Gaia's period in 88 of 363
(24%, 95% range 20-29%), the QLP re-run TTS-0180 in 6 of 47 (13%, 6-25%) (`data/bins.csv`). The
groups are different stars and the ranges overlap. A fair test searches the same stars both ways.

## Suggested test improvements

None.
