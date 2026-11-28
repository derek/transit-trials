# Red dwarfs near the south ecliptic pole with NASA light curves, never searched before (clean negative)

**In plain words:** near the south ecliptic pole TESS watches the same stars for years. Earlier runs had already
searched most of the red (M) dwarfs there, and the run in [`../mdwarf-south-cvz-qlp-2026-11-26/`](../mdwarf-south-cvz-qlp-2026-11-26/)
searched the faint ones that NASA's pipeline (TESS-SPOC) made no light curve for. That run found **82 red dwarfs that
do have a TESS-SPOC light curve but had never been screened** by this project. This run searched those 82. Sixteen
new signals stood out; every one is explained by the star itself (spots on a spinning star), an instrument pattern,
or a signal seen in only one observing season. The one known planet candidate in the sample (TOI-7615.01) was found
easily. **No new planet candidate.**

Run 26 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search over two slots: 19:02Z
(searches, real and upside-down, and a first pass of the checks) and 20:03Z (all checks re-run on today's
flatness-check fix, PR #44; fake planets re-run; verdict rows; this write-up). The 19:02Z checks were discarded:
the upside-down file was corrupted when a stopped process kept writing, and PR #44 merged in between, so every
signal here was vetted once, with the current code.

## What was searched

| | |
|---|---|
| Sample | TIC red dwarfs within 10° of the south ecliptic pole (2,600-3,900 K, T mag < 13, luminosity class DWARF, radius < 0.7 Sun) that have a TESS-SPOC light curve and no `search.screened` row in the shared verdicts table (re-checked 19:03Z: 0 already screened). **82 stars** (`data/sample.csv`; T mag 10.0-13.0, 3,170-3,890 K; 1-35 TESS-SPOC sectors, median 15). Star list from `data/coverage_from_qlp_run.csv` (the QLP run's coverage table) |
| Data | TESS-SPOC full-frame light curves through the shared cache (`lccache`); 5 stars hit a one-off MAST download error on the first try and were re-searched successfully (`scripts/retry.py`; first-try rows in `data/run/search_errors_first_try.jsonl`) |
| Method | shared toolkit `tools/transit` at main `d7ec61c` (includes PR #44's masked flatness check), periods 0.5-100 days, gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies, not candidates |
| Known-object lists | TOI list fetched 2026-11-26T02:34:21Z, CTOI list 2026-11-26T02:34:22Z, SPOC TCE table from the shared cache; period ratios n/m up to 10 (gates G0b). One TOI in the sample: TOI-7615.01 (TIC 348899056, 2.167 d, planet candidate) |

## What happened (numbers from `data/numbers.json` and `data/injections.json`)

1. **Noise baseline (upside-down null, same 82 stars):** 229 upside-down peaks were vetted and **none passed the
   other gates**, so the frozen cutoffs (SDE 12.0 per season, 14.86 all data) stand for this sample.
2. **Above the cutoff:** 81 signals on 23 stars. 47 match a known SPOC TCE or TOI (15 stars), 18 are copies of a
   stronger signal on the same star, **16 are new, and 0 of those passed the cheap gates.** First failures: light
   not flat between dips 10, secondary eclipse 2, one big event 1, uneven seasons 1, too weak 1, odd/even 1.
3. **Known planet candidate:** TOI-7615.01 found at SDE 71 (`data/toi_recovery.csv`).
4. **What the 16 new signals are** (values from `data/run/triage.jsonl`):
   - **Spotted, spinning stars (most of them).** TIC 41362286 (0.997 d) and TIC 149570686 (4.64 d) sit exactly on the
     star's own spin period; TIC 149248193 (0.500 d) is within 3% of it. TIC 349273278 (3.30 d), TIC 150032294 (4.61,
     5.45, 0.84 d) and TIC 278863611 (2.53, 2.14 d) are stars whose strongest signals are already listed by NASA as
     TCEs; the extra signals ride on very wavy light (their flatness score is 191 to 1,061, where the gate needs
     below 3), so they are spot or binary patterns, not separate planets.
   - **About one day:** TIC 29830830 (0.9998 d) and TIC 150140320 (0.967 d): a whole-day period with wavy light
     between "dips" and dips too long for the star; a familiar day-length artefact.
   - **One season only:** TIC 150098169 (0.557 d and 1.686 d, ~460-500 ppm). The light is flat and the shape is fine,
     but the signal shows up in only one observing season, and the 1.686-day one is also too weak (SNR 6.5, needs 7).
     The two periods are almost exactly 1:3, which points to one weak pattern rather than two planets. Not a
     candidate; worth re-checking when more TESS sectors arrive.
   - **One big event:** TIC 300378177 (63.5 d): 73% of the signal comes from a single dip, in one season.
   - **The ~100-day pattern:** TIC 41362286 (99.4 d), the same instrument effect seen in other runs.
   - **TIC 277102246 (1.257 d, 156 ppm):** odd and even dips differ, it falls at half the 2.51-day spin period and the
     light is wavy: spin, not a transit.
5. **Fake planets:** see the section below.

## Fake planets (how much this search can see)

40 fake planets (1-4 Earth radii, periods 0.5-30 days, random stars of the sample) were planted in these same
light curves and searched and vetted exactly like the real data (`data/injections.json`, raw rows in
`data/run/inject_*.jsonl`). **20 were found above the cutoff and 16 of those passed the cheap gates.**

| Fake planets | Planted | Found | Passed gates |
|---|---|---|---|
| 1-2 Earth radii, under 5 days | 13 | 4 | 4 |
| 1-2 Earth radii, 5-30 days | 8 | 0 | 0 |
| 2-4 Earth radii, under 5 days | 11 | 11 | 8 |
| 2-4 Earth radii, 5-30 days | 8 | 5 | 4 |

Of the 4 found-but-rejected fakes, 2 failed the flatness check first and 2 the uneven-seasons check. The same 40
fakes (same random seed) were run at 19:02Z with the code from before PR #44: then only **8** passed, 7 of the 12
rejections being the flatness check. With the fix, 8 more fakes pass and no fake that passed before fails now. So
the fix doubles how many real planets of this kind would survive, and it let no extra false alarms through the
upside-down test (still 0).

## What a negative here means (and doesn't)

No planet bigger than about 2 Earth radii on an orbit shorter than about 5 days hides in these 82 stars' TESS-SPOC
data with a clean signal: all 11 such fakes were found and 8 of 11 passed. Planets of 2-4 Earth radii on 5-30-day
orbits are found about two times in three, and planets smaller than 2 Earth radii are usually missed (4 of 21
found, none beyond 5 days). Stars with only a few TESS-SPOC sectors (some have 1-3) are covered less well than the
median star (15 sectors). This is a 40-fake sample, so each number is rough (plus or minus 10-15 points).

Per-star results are in the shared verdicts table, sample `mdwarfs-south-cvz-spoc` (run ids listed in
`provenance.json`).

## Things this run learned

- **Today's flatness fix doubled the fake planets that survive (8 to 16 of 40) and changed no real verdict.** Re-vetting with PR #44's masked detrend gave the same
  81 / 47 / 18 / 16 / 0 funnel as the pre-fix first pass: the signals it rejected are genuinely wavy (flatness score 11 to
  1,061, gate needs below 3), not planets whose own dips pulled the baseline down.
- **Spin echoes again** (TIC 41362286, 149570686, 149248193 at about 1 x spin period; TIC 277102246 at 1/2): the
  rotation gate caught two of them, the flatness gate the rest. Logged in the hourly ledger for the scorecard.
- **Do not reuse a part-written triage file:** after killing a triage process, write to a new file (or wipe the
  directory) before re-running; leftover pool workers can keep appending (now in the hourly run notes).

## Files

| Path | What |
|---|---|
| `scripts/prefetch.py`, `scripts/srch.py`, `scripts/retry.py` | download, search (real and upside-down, `srch.py K 4`), re-try the 5 download errors |
| `scripts/triage.py` | vet every peak above SDE 8 with periodic_gates_v5 (real and upside-down) |
| `scripts/analyse.py` | cutoffs from the null, funnel, `numbers.json`, verdict rows (from `data/`: `analyse.py run . --record`) |
| `scripts/inject_run.py`, `scripts/record_inject.py` | 40 fake planets (`inject_run.py K 4 10 11`, K = 0-3) and their verdict rows |
| `scripts/toi_recovery.py` | known-TOI check |
| `data/run/` | raw search, triage and injection rows (JSON lines) |
| `data/numbers.json`, `data/injections.json`, `data/toi_recovery.csv` | headline numbers (recomputed from `data/run/`) |

To regenerate: light curves come from MAST through `lccache` (not stored here); run the scripts above from `data/`
in the order listed.
