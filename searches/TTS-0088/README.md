# Re-checking signals thrown out by the old flatness test (TTS-0088, 30 Nov 2026)

**Result: no lost candidate.** Of 327 real signals (206 stars) that the old flatness test had ruled out, with every
other cheap test passed, none passes today's cheap tests (fewer than 1 in 100 at 95% confidence: under 3/322
measured). The same re-check on the upside-down copies of the data let one false alarm through, which is a warning
about the new flatness rule (section 4). Not a search: no light curve was searched again.

## 1. Why

The flatness test (gate `G1_oot`) asks whether the light curve is flat between dips. The blind test (TTS-0057)
showed it threw out real planets about as often as false alarms, and pi Men c, a confirmed planet, failed it. The fix
(PR #250, merged 29 Nov, `calibration/periodic_gates_v7.yaml`) lets a signal through when the leftover wiggles are
small next to the dip and are explained by slow noise, and cleans strongly variable stars with a notch filter.
Earlier searches were judged with the old test, so their "nothing found" could hide a planet. This run goes back.

## 2. What was re-checked (`scripts/select_from_verdicts.py`, `scripts/stored_numbers_check.py`)

Every stored triage row in `searches/TTS-*/data/` (24,973 rows) whose only failed gate was `G1_oot`: 522 signals
in 25 toolkit searches, real and upside-down alike, the same rule for both. Copies of a stronger signal (`dup_of`)
were kept with their originals, as in `pipeline.candidate_rows`. Also the older planet runs 2 and 3 (TTS-0004,
TTS-0005), whose logs keep only the first failed test: the 164 signals whose first failure was flatness.

Left out: the blind test TTS-0057 (re-scored in its own thread, sealed key untouched) and the heartbeat search
TTS-0046 (its verdicts were "not measured", not flatness rule-outs).

## 3. How, cheapest first

1. **Stored numbers, new rule (seconds).** The v7 rule applied to the numbers each search saved: 0 of 522 pass.
   The leftovers are large: half the signals have leftovers above 47% of the dip, and none is under the 3% the new
   rule allows. The new rule helps strong dips on long light curves, and these are weak signals.
2. **Re-measured with today's code (`scripts/remeasure.py`, 13 minutes on 4 cores).** Each stored signal (period,
   duration, search score, earlier masked signals) re-measured on the cached light curve with today's `vet.measure`
   (notch cleaning included) and judged with `periodic_gates_v7`, using each search's own score cutoff. Catalogue
   checks (known TOI, NASA TCE) were not re-run: they had passed, and anything passing now would get a fresh
   cross-match before vetting. The legacy runs 2-3 were re-measured the same way (`scripts/legacy.py`); their
   search scores came from older code, so there the score gate is information only.

| | Real | Upside-down |
| --- | ---: | ---: |
| Signals re-measured | 327 (206 stars) | 371 (174 stars) |
| Not measured (no TESS-SPOC light curve; QLP-only stars of TTS-0019, TTS-0022) | 5 | 4 |
| Flat enough now | 33 | 14 |
| Pass every cheap test now | **0** | **1** |

Of the 47 that are flat enough now, 46 pass by the old rule (their flatness number fell below 3 after
re-measuring) and only 1 by the new leftovers rule (TIC 288735205, run 3, a deep dip with a second eclipse: an
eclipsing pair). Most then fail on signal strength, a weak season or one dip carrying the signal
(`data/remeasured_summary.csv`, `data/legacy_summary.csv`). Counts by search: `data/by_search.csv`.

One legacy signal passed every test except the score: TIC 281979481 at 0.54179 days (run 3). It is TOI 274.01,
already on NASA's list as a false positive, so it fails the known-object check (list fetched 2026-11-29T05:59Z).

Because nothing real passed, no signal went on to LEO-Vetter, TRICERATOPS, pixel tests or the literature look-up.

## 4. The upside-down false alarm

TIC 30270183 (TTS-0017), upside-down copy: a 69 ppm "dip" every 0.56459 days with a per-season score of 50.2
(cutoff 12.0) now passes every cheap test. Its flatness number fell from 13.3 (stored, 26 Nov code) to 2.92
(today's code), so it passes the old part of the rule, not the new leftovers part. Real data from that search had
nothing that passes, so no verdict changes; it is recorded as a null survivor of the re-measured run. It shows that
today's code lets through upside-down signals that the stored numbers did not: 1 of 367 measured (95% range
0.05-1.5%). The PR #250 check of the new rule used stored numbers, so it could not see this.

## 5. Signals ruled out by the star-density test

The thread fixing the dip-shape test found that the density fits ("shape fits the star") had not converged. No
past rule-out rests on that test alone, or on it plus flatness: it failed on 7 real signals, and each also failed an
independent test (a neighbour star is the source, a Gaia binary orbit, a TRICERATOPS score)
(`data/density_fails.csv`). One star gets a second pass after that fix merges: TIC 229762720 (0.70543 d, TTS-0076
and TTS-0078), whose other failed test, the radius-ratio shape test, comes from the same fit. Not re-vetted here.

## 6. Records

Verdict rows (source `searches/TTS-0088`, model claude-opus-5-5): `2026-11-30_revet-flatness-v7_77b298` (real),
`2026-11-30_revet-flatness-v7_d53030` (upside-down, with the null-survivor row for TIC 30270183),
`2026-11-30_revet-flatness-v7-legacy_6b27e0` (runs 2-3, real), `..._ac48f0` (run 2, upside-down) and `..._9636d2`
(TIC 281979481 is TOI 274.01). The old `vet.oot_chi2` rows of the 409 re-checked run/star pairs are marked
superseded with a note pointing here (`scripts/supersede_old_rows.py`). Re-running: `scripts/remeasure.py` needs the
shared light-curve cache; everything else reads the files in `data/`.

## Suggested test improvements

1. **Re-measure the frozen upside-down null with today's code before the next judging change.** Today's code turns
   1 of 367 upside-down flatness rule-outs into a full pass (95% range 0.05-1.5%), through a lower flatness number,
   not the new rule. The PR #250 null check used stored numbers. Cost: about 15 minutes on 4 cores for the 5,680
   frozen null signals. Sureness: likely (one signal so far).
2. **None for the flatness rule itself.** It rescues no weak signal, as designed; past negatives stand. Sureness:
   clear, from this run.
