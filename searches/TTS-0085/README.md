# TTS-0085: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 2 (clean negative)

**In plain words:** we searched the next 64 bright subgiants (stars a little heavier than the Sun that have used
up the hydrogen in their cores and swollen to about twice its size) near the south ecliptic pole, where TESS
watches most of the year. A planet crossing a big star takes a long time, so these transits are long and shallow.
**No new planet candidate.** 20 new signals stood out from the noise. 18 failed a cheap check: the stars' own
flicker and spots, an odd/even difference or a second dip. **Two failed only the flatness check, which is known to
be too strict, so they are held for re-check rather than ruled out**, but both also show up just as strongly in
the upside-down copy of the light curve, which a real dip would not do. None of these stars had been searched for
repeating dips before.

Run 29 November 2026 by Claude (model `claude-opus-5-5`) for Derek (one of two extra hunts he asked for). Verdict
rows: sample `subgiants-south-cvz-s2` in the shared verdicts table (runs `2026-11-29_subgiants-south-cvz-s2_ff9223`
real, `_49f083` upside-down, `_24bebe` planted fakes).

## What was searched

| | |
|---|---|
| Sample | 64 stars (`data/sample.csv`): the next 64 nearest the south ecliptic pole from [TTS-0076](../TTS-0076/)'s `not_yet_searched.csv` (TIC log g 3.5-4.1, radius 1.6-3.5 Sun, 5,000-6,800 K, T mag < 10, contamination ratio < 0.1), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 3.5-5.4° from the pole. T mag 6.5-10.0 (median 9.6), radius 1.6-3.1 Sun (median 2.1), 0.96-1.46 Sun masses, 63-503 parsecs |
| Not searched yet | 524 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 3 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 64 of 64 searched, 0 unmeasured |
| Method | Same scripts as TTS-0076, shared toolkit `tools/transit` unchanged at main `433a069`: periods 0.5-400 days, trial box lengths scaled to each star's density (so they reach the long durations this search is about). Cheap gates `calibration/periodic_gates_v6.yaml` (frozen, unchanged). Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. One change in recording only: a new signal whose only failed gate is G1_oot is written to the verdicts table as `unmeasured` ("held for re-check"), not as ruled out, because G1_oot is known to be too strict and is being fixed |
| Known-object lists | TOI list fetched 2026-11-29T05:59:14Z, CTOI 2026-11-29T05:59:16Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 64 stars, the same code):** 443 upside-down peaks vetted; the best
   upside-down signal passing every other gate scored 10.2, below the frozen cutoffs, so **the frozen cutoffs (12.0
   per season / 14.86 all data) stand.**
2. **Above the cutoff:** 93 real search rows, which are 25 separate signals on 17 stars. 5 match a SPOC TCE (5 stars),
   **20 are new (on 13 stars), and 0 passed every cheap gate.**

| New signals | Count | First check failed |
|---|---|---|
| Shorter than 5 days | 13 | light wavy between dips (G1_oot) 11, second dip at half phase (G1_sec) 2 |
| 5-100 days | 2 | G1_oot 2 (106 and 294 ppm, on spotty stars; both also fail other checks) |
| Longer than 100 days | 5 | odd/even not measurable (G1_oe) 5: one-off events, see below |

- **Held for re-check (failed only G1_oot): 2 signals.**
  - TIC 309759819 at 0.6391 d (33 ppm, 3.3 h). The upside-down light curve shows the same period even more
    cleanly (score 28.9 upside down vs 41.0 real), so it is a symmetric brightness wave of this 6,500 K star
    (likely pulsation), not a dip.
  - TIC 389922871 at 2.1488 d (63 ppm, 11.6 h). The period equals the star's own brightness wave (2.1487 d) and
    shows up upside down too (score 20.2). A starspot pattern on a 3-Sun-radius star.
  Neither is a lead, but by the standing rule they wait for the fixed flatness test rather than being ruled out.
  The narrow flatness fix `periodic_gates_v7` merged while this run was being written up; this run used v6. Both
  signals still fail the v7 version too (red-noise χ² 7.3 and 3.0, not under 3; leftovers 31% and 21% of the dip,
  not under 3%; values from `data/triage.jsonl.gz`), so they stay held for the wider rethink. The fakes were not
  re-scored with v7.
- **The other short ones are the stars' own flicker** (20-294 ppm on stars whose light between "dips" is far from
  flat), or have a second dip half an orbit later (TIC 167367014 at 0.821 d, 240 ppm; TIC 150301529 at 0.673 d),
  the mark of a pair of stars.
- **The five long ones** are single events, not repeating dips: three on TIC 149976535 (all the same ~2,000-2,500
  ppm, 10-14 h dip at BTJD 1375.7, sector 2) and one each on TIC 177036769 (396 d) and TIC 372851296 (263 d). The
  TIC 149976535 event sits in a stretch of sector 2 with strong scattered-light trends and scatter (we looked at
  the light curve: the "dip" is the low part of a ramp, with the flux rising sharply just after it). It would be
  bigger than any planet (G3_size: about 9 Earth radii), seen once only. Not a lead.

## How sensitive the search is (fake planets, `data/injections.json`)

40 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 77; TTS-0076
used 76):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 40 | 33 (95% range 68-91%) | 9 (12-38%) |
| 3-6 Earth radii | 25 | 18 | 7 |
| 6-12 Earth radii | 15 | 15 | 2 |

As in slice 1, **the search finds most of these long transits and the gates lose them.** Of the 24 found fakes
the gates stopped, 19 failed the flatness check G1_oot first (16 failed only that check), 3 the size check G3
and 2 the second-dip check. This is more evidence for the flatness fix already under way (ledger findings).

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows incl. held-for-re-check, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0076's `not_yet_searched.csv`, `python3 pick2.py 64`, then
`TT_TOOLS=<repo>/tools NUMBA_NUM_THREADS=1 python3 srch.py K 8` for K = 0..7, `triage.py run`,
`analyse.py run out`, `inject_run.py K 2 20 77` for K = 0, 1 and `record_inject.py run out/injections.json`.
