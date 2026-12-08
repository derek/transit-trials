# Heartbeat stars near the south ecliptic pole, re-checked on DIPLO 0.17.0 (2026-12-08)

**In plain words.** In November (TTS-0046) we looked for "heartbeat" stars, pairs of stars on a stretched orbit that
give a small brightness blip each time they swing close, among 210 hot stars near the south sky pole. Every real signal
was thrown out by the planet-style checks, mostly the "wavy light between events" check (G1_oot), which has been
rewritten since. This run re-vets the same saved signals with the newest checks.

**Result: no change.** With the newest checks no signal passes, and the heartbeat-specific check set gives the same four
signals on three stars as in November. Still no heartbeat candidate.

| | TTS-0046 (Nov, `periodic_gates_v6`) | This run (`periodic_gates_v11`) | File |
|---|---|---|---|
| Stars, real and upside-down | 210 / 210 | 210 / 210 | `data/numbers_planet.json` |
| Signals above the cutoff, planet checks | 513 | 439 | same |
| Copies of a stronger signal | 196 | 164 | same |
| Share a period with a known variable | 99 | 79 | same |
| Not known, not a copy | 218 | 196 | same |
| First failed check of those | wavy light 143, second eclipse 71, other 4 | wavy light 124, second eclipse 63, other 9 | same |
| Passed every check | 0 | 0 | same |
| Upside-down cutoff (coherent / semi) | 15.8 / 12.0 | 43.3 / 12.0 | same |
| Heartbeat-specific set: passed | 4 | 4 (same stars: TIC 167249549, 167416766, 179575669 twice) | `data/numbers_heartbeat.json` |

The heartbeat-specific set (no second-eclipse or wavy-light check) has a cutoff of 445 (semi) and 1280 (coherent), set by
the upside-down run, and its four passers are the same as in November. They score 660 to 1650, with sizes of 345 to 1990
ppm, at periods 0.56, 0.57, 1.2 and 3.1 days: the look of ordinary pulsating stars, which this set cannot tell from
heartbeats. They are not leads. A new check would have to separate heartbeats from pulsation first.

**What this run is and is not.** The saved search signals of TTS-0046 (found with the older cleaning, same stars) were
re-vetted with `periodic_gates_v11` from DIPLO 0.17.0 (release commit `bbeb77b7d475a66dd27d751005e67b4a0cf7ec26`,
newest official, from PyPI), identically for the real run and the upside-down copy, cost cap as before (two strongest peaks
per score type per star). The search itself was not re-run, and no fake heartbeats were planted again, so what a
negative means for real heartbeats is still what TTS-0046 measured (13 of 24 planted found, none passing the planet
checks). Of the 439 signals above the cutoff, 133 stars were involved. The raw saved signals are in `data/run/` (gzipped);
`scripts/analyse.py` reads them unzipped. No verdicts rows were added: the planet-check outcomes and the old
"unmeasured" rows of TTS-0046 stay the record, because no gate set exists yet that works for heartbeats.
Data source: the shared cache (TESS-SPOC light curves), no archive was queried. Write-up drafted by hand (not the Haiku tool) for time.

TRICERATOPS: none needed; nothing survived.

## Hunch
Hunch: none this run.

## Suggested test improvements
None. (The wavy-light check still fails 124 of 196 unknown signals, but pulsating stars look the same upside down, so this run gives no measured case for loosening it.)
