# TTS-0112: long-lasting transits around bright subgiant stars, southern continuous-viewing zone, slice 19 (no candidate)

**In plain words:** we searched the next 24 bright subgiants (stars a little heavier than the Sun that have used up the
hydrogen in their cores and swollen to about 1.7 to 3.1 times its size) near the south ecliptic pole, where TESS watches
most of the year. **No candidate.** Twelve signals on 8 stars stood out from the noise. Five of them, on 3 stars, are
dips NASA already lists (SPOC TCEs). The 7 new ones, on 6 stars, all fail at least two cheap checks, so none is held
for a re-check either. The strongest new one (TIC 364394197, every 12.37 days) is discussed below: its dips last about
35 hours, more than three times as long as a planet on that orbit could take to cross this star, and the light between
dips is not flat, so it looks like the star's own brightness changes or light from another star.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`subgiants-south-cvz-s19` in the shared verdicts table (runs `2026-12-01_subgiants-south-cvz-s19_0a4739` real,
`_ef2831` upside-down, `_561225` fake planets).

## What was searched

| | |
|---|---|
| Sample | 24 stars (`data/sample.csv`): the next 24 nearest the south ecliptic pole from [TTS-0111](../TTS-0111/)'s `not_yet_searched.csv` (TIC radius 1.69-3.15 Sun, T mag 7.2-10.0), re-checked against the verdicts table at pick time (`scripts/pick2.py`; none had been searched since). They lie 11.43-11.74° from the pole |
| Not searched yet | 28 more stars of the same kind farther from the pole (`data/not_yet_searched.csv`), queued as slice 20 (the last) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 24 of 24 searched, 0 unmeasured, 0 gate errors |
| Method | Same scripts as TTS-0111 (DIPLO 0.1.0 from `requirements.lock`; only the sample name, source folder and fake-planet seed changed). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-11-30T06:04:13Z, CTOI 2026-11-30T06:04:19Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; pick 2.5 min; search 13 min (01:51-02:05 UTC, 4 processes, 20 fakes alongside); gates 13 min (02:05-02:18 UTC); whole run ~50 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 24 stars, the same code):** 161 upside-down peaks vetted. The strongest
   upside-down signal passing every other gate scored 11.82 (TIC 25063396, 5.60 d), below the frozen cutoffs (12.0 per
   season, 14.86 all data), so the frozen cutoffs stand.
2. **Above the cutoff:** 42 real search rows, which are 12 separate signals on 8 stars.
   - **5 are already known to NASA** (gate G0b_tce), on 3 stars: TIC 306671851 at 1.308 d (two rows), TIC 306633087 at
     0.745 d and 0.621 d, TIC 306577943 at 0.5695 d. All five also fail the flatness check.
   - **7 are new, on 6 stars, and none passed every cheap check:**

| New signal | Period | Depth | Score | Failed checks |
|---|---|---|---|---|
| TIC 364394197 | 12.37 d | 126 ppm | 30.4 (per season; 51.6 for a merged copy) | flatness (G1_oot 17.6, cutoff 3) and dip length (G4_dur: 3.4 times the longest a planet could make, limit 2) |
| TIC 364394197 | 12.40 d | 89 ppm | 22.5 (all data) | flatness and "seen in single events" (G1_single); a near-copy of the 12.37 d signal |
| TIC 306671851 | 0.679 d | 49 ppm | 28.3 (per season) | second eclipse (G1_sec) and flatness; same star as NASA's 1.308 d detection |
| TIC 382437030 | 24.31 d | 35 ppm | 17.0 (all data) | flatness, not seen in every season (G1_seasons), dip length |
| TIC 287273244 | 2.252 d | 51 ppm | 15.5 (per season) | flatness, star's spin period (G1_rot), dip length |
| TIC 38827175 | 1.464 d | 22 ppm | 14.9 (all data) | second eclipse and flatness |
| TIC 279051829 | 349.2 d | 384 ppm | 12.1 (per season) | odd/even dips differ (G1_oe), flatness, one event dominates, too few dips (G2_ntr) |

**About TIC 364394197** (6,600 K, 2.7 Sun radii, T 9.26; not a TOI, CTOI or SPOC TCE): the dip repeats 69 times, odd and
even dips match and there is no second eclipse, which is why it scored so high. But a planet on a 12.37-day circular
orbit around this star would cross it in about 10 hours, and the measured dip lasts about 35 hours. A dip that long and
that shallow (0.012%) is what a slow brightness wave on the star, or a fainter eclipsing pair blended into the same
pixels, usually looks like, and the light between dips is far from flat (17.6 against a cutoff of 3). Under the
project's rules it is ruled out at the cheap stage; it is not held for a re-check because it fails a second check
besides flatness. No deep tests, TRICERATOPS or literature look-up were run, since nothing passed; NASA's full-frame
report was not checked (nothing here is claimed as new).

## How sensitive the search is (fake planets, `data/injections.json`)

20 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 3-12 Earth radii,
3-80 days) planted into these stars' own light curves and run through the same search and gates (seed 94; TTS-0111
used 93):

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 20 | 18 (95% range 70-97%) | 7 (18-57%) |

The two missed fakes: a 78.1 d, 3.4 Earth-radius planet on TIC 350840554 was not picked up at the right period, and a
15.7 d, 3.2 Earth-radius planet on TIC 382437030 was found but scored 14.2, just below the 14.86 cutoff. Of the 11 found
fakes the gates stopped, 7 failed the size check G3 first (giant-sized dips are leads by design, never a pass) and 4
the flatness check G1_oot. Slices 4-18 kept 8, 7, 4, 11, 7, 4, 3, 9, 7, 8, 5, 9, 8, 7 and 4 of 20.

## Suggested test improvements

None new. This run adds numbers to one weakness already in the ledger findings:
- **Flatness check on long transits** (G1_oot, already listed; fix held for a DIPLO release): 4 of the 20 planted fakes
  failed G1_oot first (95% range 8-42%); across slices 4-19 that is 78 of 320 (95% range 20-29%). How sure: **likely**.

## Files

- `scripts/`: `pick2.py` (sample), `srch.py` (real and upside-down search), `triage.py` (gates), `analyse.py`
  (cutoff, signals, verdict rows, `numbers.json`), `inject_run.py`, `record_inject.py` (fakes). Run from a work folder
  holding `sample.csv`: `srch.py K 4` for K = 0-3, `inject_run.py K 2 10 94` for K = 0-1, `triage.py run`, then
  `analyse.py run out --record` and `NUMBERS=out/numbers.json record_inject.py run out/injections.json --record`
  (`TT_MODEL` and `NUMBA_NUM_THREADS=1` set).
- `data/`: sample, remaining stars, search and gate output (gzipped JSON lines), fake-planet rows and summary, known-list
  fetch times. `numbers.json`: every number quoted above. `provenance.json`: versions and file hashes.
- Light curves are not stored here; `lccache` downloads them again from MAST.
