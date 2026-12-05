# TTS-0188: TESS check of the last four bright Gaia transit candidates that are on no NASA list (ledger line B28c)

**Result: no dip at Gaia's period in any of the four stars, and no candidate.** Two of the four are noisy (MIT QLP curves
where a planted fake planet was not found), so only the other two count as well measured. That completes the 14 brightest
clean stars: 0 of 11 well-measured stars dip at Gaia's period (95% range 0-26%).

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim regularly, like a planet crossing the star. 468 are on no TOI, CTOI or
NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) picked the 14 brightest clean ones; TTS-0186 did rows 1-5, TTS-0187
rows 6-10, this run rows 11-14 (`transit_shortlists.csv`, set bright14). If Gaia's dippers are mostly real, TESS should see
the dips; if not, Gaia's period may be wrong or the signal noise or a variable star.

## What was done (`scripts/`, `data/`; same steps as TTS-0187, scripts unchanged except 4 workers instead of 5)
1. Matched each Gaia position to the TESS Input Catalog (MAST, within 15 arcsec, Gaia G within 0.5 mag): 4 of 4 matched, one
   star each in range (`data/sample.csv`). All were observed in 3-10 TESS sectors.
2. Light curves via the cache: NASA 2-minute (SPOC) for TIC 307155819 and 334173734; MIT QLP for TIC 30423243 and 350055250.
3. DIPLO 0.5.0 periodic search (frozen `periodic_gates_v8` cuts, nothing changed), 0.4-15 d, real, upside down, and with one
   planted fake (2,000 ppm, 2.5 h, 3.3 d). A fake counts as found if a peak within 2% of 3.3 d beats the coherent bar (SDE 14.86).
4. A direct fold at Gaia's period and 1/3, 1/2, 2/3, 3/2, 2, 3 times it, using Gaia's duration, best phase, real and upside down
   (`data/fold.csv`).
No odd/even, pixel, literature or TRICERATOPS step was run: there is no signal to vet.

## What we found (`data/numbers.json`, `data/fold.csv`, `data/search.jsonl`, `data/peaks_summary.txt`)
| Star (TIC) | Gaia period | Curve, point scatter | Fold at Gaia period: real / upside down (signal-to-noise) | Best of 7 periods, real / upside down | Depth limit at Gaia period | Planted fake found |
| --- | --- | --- | --- | --- | --- | --- |
| Gaia-TROI-00945 (30423243) | 0.539 d | QLP, 2,250 ppm | 3.8 / 2.1 | 4.0 (at 1/3) / 2.4 | ~430 ppm | no (SDE 14.3, bar 14.86) |
| Gaia-TROI-01243 (307155819) | 0.848 d | SPOC, 960 ppm | 2.6 / 2.9 | 3.2 / 3.5 | ~210 ppm | yes |
| Gaia-TROI-01082 (350055250) | 0.857 d | QLP, 3,580 ppm | 0.8 / 1.8 | 1.0 / 2.0 | ~880 ppm | no |
| Gaia-TROI-00975 (334173734) | 8.757 d | SPOC, 770 ppm | 3.6 / 3.5 | 5.3 (at 3/2) / 3.9 | ~345 ppm | yes |

- Nothing reaches 4 signal-to-noise at Gaia's own period and the upside-down curve does about as well, which is what noise
  looks like. 00975's 5.3 at 1.5 times Gaia's period (13 d) is one of seven periods tried, has few dips, and the full search
  has no peak there: not supported.
- The strongest real search peak overall is 0.9938 d in 01243 (SDE 12.8, upside down 9.2). It is not at a simple ratio of
  Gaia's 0.848 d and it is below the frozen coherent bar (14.86), so it fails the first gate. A 26-minute dip at that period
  is also unlike a planet on a K dwarf of this brightness. Not followed up; when in doubt, not a lead.
- The two QLP stars (00945, 01082) are noisy: the planted fake was missed (00945 reached SDE 14.3 against the 14.86 bar; 01082
  not at all), so TESS could miss a Gaia-sized dip in them. They are weak measurements, counted separately below. 01082's
  upside-down search peak (SDE 18.2 at 14.6 d) beats every real peak, a sign of variable-star or systematic noise.

## Counts for the hunch (lead H-184006 / ledger H-0186)
All 14 bright14 stars: TTS-0186 4 measured (1 unmeasured), TTS-0187 5, this run 2 well measured + 2 weak + 0 unmeasured.
**0 of 11 well-measured stars dip at Gaia's period, 95% range 0-26% (Wilson); 0 of 13 (0-23%) if the two weak ones are
counted.** One star (Gaia-TROI-01128, TTS-0186) stays unmeasured. The counts come from `searches/TTS-0186..0188/data/numbers.json`.

## Hunch
Hunch (not a finding): the pattern holds across the whole bright set. None of the 11 well-measured Gaia-listed dippers on no
NASA list shows a TESS dip at Gaia's period (0-26%), so Gaia's transit list for bright stars is probably mostly period errors or
noise rather than planets. Test: the same on a random sample of the other unlisted stars (a fainter, different population).

## Suggested test improvements
none.

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP, 5 Dec 2026); TIC via MAST (no timeout); light curves
via the cache (NASA SPOC, MIT QLP); sector lists via MAST. No outage; no mirror needed. No verdicts-table rows were written
(none was written for TTS-0186 or 0187 either). The write-up was drafted by hand, not by Haiku.
