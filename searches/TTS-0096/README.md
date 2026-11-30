# TTS-0096: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 4 (no candidate)

**In plain words:** we searched the next 32 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about twice its size) near the south ecliptic pole, where TESS watches most of
the year. **No candidate.** Two new signals stood out from the noise and neither looks like a planet. One is a steady
0.692-day rhythm on TIC 55293484 that shows up just as strongly when the light curve is turned upside down, which means
it is a smooth wave in the star's light (most likely the star pulsating or a spot turning with it), not a dip. The other
is a deep, 18-hour event every 173 days on TIC 30311749 (only two events seen) that fails five cheap checks, including
the odd/even check and the size check (far bigger than a planet). Four more signals are NASA detections
already (TCEs). Because the pulsating star's upside-down copy scored high, this slice's bar for repeating signals was
raised from 14.86 to 33.3, which cost 3 of 20 planted fake planets; that is the known "pulsating stars push the cutoff
up" problem, held for a fix after the DIPLO switch.

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s4` in the shared verdicts table.

## What was searched

| | |
|---|---|
| Sample | 32 stars (`data/sample.csv`): the next 32 nearest the south ecliptic pole from [TTS-0092](../TTS-0092/)'s `not_yet_searched.csv` (TIC log g 3.5-4.1, radius 1.6-3.1 Sun, 5,470-6,610 K, T mag 7.5-10.0, contamination ratio < 0.1), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 6.12-6.64° from the pole. The queue line asked for 64; this machine had 4 cores, so 32 fit the hour |
| Not searched yet | 460 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 5 |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 32 of 32 searched, 0 unmeasured |
| Method | Same scripts as TTS-0092 (shared toolkit `tools/transit` unchanged at main `5710f52`), frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows. A new signal whose only failed gate is G1_oot is written as "held for re-check" (PROCESS_GUIDE). One change to the recording script only: `analyse.py` hands the shared verdicts table to `record.Recorder` directly, because `record._vd()` on main fails (it imports `transit.data.SHARED`, removed in commit 991f7dc); same table, same rows, no result changes |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-29T21:27:29Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 32 stars, the same code):** 224 upside-down peaks vetted; 5 upside-down
   signals passed every other gate. The strongest, TIC 55293484 at 0.6923 d, scored 33.3 in the all-data (coherent)
   search, above the frozen 14.86, so **this slice's coherent cutoff is 33.3**; the per-season cutoff stays at the
   frozen 12.0. The second, TIC 55759485 at 0.5601 d, scored 21.1. Both are short-period smooth rhythms.
2. **Above the cutoff:** 30 real search rows, which are 6 separate signals on 5 stars. 4 match a SPOC TCE (4 stars:
   TIC 149217937 0.743 d, 149497543 0.522 d, 30274184 0.999 d, 30311749 0.837 d), **2 are new, and none passed every
   cheap gate.**

| New signal | Period | Depth | Result |
|---|---|---|---|
| TIC 55293484 | 0.6923 d | 48 ppm | failed only the flatness check (G1_oot, 16.0): written as "held for re-check" per the guide, but the upside-down copy of the same star shows the same period at almost the same strength (33.3 vs 37.3), so this is a smooth wave in the star's light, not a dip |
| TIC 30311749 | 173.0 d | 2,731 ppm | odd and even events differ (G1_oe), second dip (G1_sec), wavy light (G1_oot), too few events (G2_ntr: 2) and far bigger than a planet (G3_size: about 9 times the size limit); the star also has a NASA TCE at 0.837 d |

**About TIC 55293484** (T mag 9.3, 6,290 K, 2.5 Sun radii, 282 pc; from `data/sample.csv` and `data/triage.jsonl.gz`):
the 0.6923-day signal is 48 ppm deep, lasts 3.3 hours by the box fit and has S/N 14. A true transit makes the star
fainter only; turning the light curve upside down should make it vanish. Here the upside-down search finds the same
0.6923-day period passing every gate except the known-object check, at 33.3. A signal that looks the same either way up
is a symmetric wave, which is what pulsation (stars near 6,300 K often pulse gently over a fraction of a day to a few
days, so-called γ Doradus pulsations) or a rotating spot makes. It stays held for re-check only because of the guide's
G1_oot rule; it is not a candidate and is not followed up.

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 79; TTS-0092
used 78):

| | Planted | Found above this slice's cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 16 (95% range 58-92%) | 8 (22-61%) |

3 fakes were found at the right period but scored below the raised 33.3 cutoff (16.3, 19.8 and 27.2): all three would
have counted as found under the frozen 14.86. Of the 8 found fakes the gates stopped, 5 failed the size check G3 first
(fakes up to 12 Earth widths on 2-Sun-radius stars can look bigger than a planet) and 3 the flatness check G1_oot.
Slice 3 (TTS-0092, frozen cutoffs) found 19/20 (76-99%) and kept 8/20 (22-61%); the ranges overlap.

## Suggested test improvements

None new. This run adds numbers to two weaknesses already in the ledger findings:
- **Pulsating stars push the cutoff up** (already listed; fix held until after the DIPLO switch): here one star's
  0.69-day rhythm, equally strong upside down, raised the all-data cutoff from 14.86 to 33.3, and 3 of 20 planted fakes
  (95% range 5-36%) were then lost below it. The cost side: under the frozen 14.86, the upside-down signals at 33.3 and
  21.1 would both have counted as false alarms, so simply keeping the frozen value is not the fix; removing the
  rhythm before searching (pre-whitening) is. How sure: **likely** (clear cause, small count).
- **Flatness check on long transits** (already listed): 3 of 8 found fakes the gates stopped failed G1_oot first.

Not a test weakness but a code fault worth a fix: `transit.record.Recorder` without an explicit `vd=` crashes on main
(`ImportError: cannot import name 'SHARED' from 'transit.data'`, since commit 991f7dc on 29 Nov), so any search script
that records verdicts through the Recorder fails at the last step. Worked around here by passing the table in.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes), `deep.py` and `side.py`
  (deep tests on one survivor; not needed this time)
- `data/`: sample, remaining stars, search and gate output (gzipped), fakes, list fetch times
- `provenance.json`: code version, packages, input hashes

To re-run: `cd` to a work folder holding TTS-0092's `not_yet_searched.csv`, `python3 pick2.py 32`, then
`TT_TOOLS=<repo>/tools python3 srch.py K 4` for K = 0..3, `triage.py run`, `analyse.py run out --record`,
`inject_run.py K 2 10 79` for K = 0, 1, `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`.
