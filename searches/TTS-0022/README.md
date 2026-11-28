# Faint red dwarfs near the south ecliptic pole, with MIT Quick-Look light curves (clean negative)

**In plain words:** this is the southern twin of the northern Quick-Look run
([`../mdwarf-north-cvz-qlp-2026-11-26/`](../mdwarf-north-cvz-qlp-2026-11-26/)). It searched 42 faint red (M) dwarfs
near the south ecliptic pole, where TESS looks almost all the time, that NASA's own pipeline (TESS-SPOC) never made
light curves for. MIT's Quick-Look Pipeline (QLP) did, with 31-44 months of TESS data per star. Three stars gave
strong signals; all three are explained by the star itself (spots on a spinning star) or by the ~100-day
instrument pattern seen in other runs. **No new planet candidate.**

Run 26 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search spread over three hourly
slots: 16:03Z (Gaia pre-selection; NASA's star catalogue service hung), 17:02Z (star list and search), 18:02Z
(verdict rows, fake planets, this write-up).

## What was searched

| | |
|---|---|
| Sample | TIC red dwarfs within 10° of the south ecliptic pole: 2,600-3,900 K, T mag < 13, luminosity class DWARF, radius < 0.7 Sun. Found via a Gaia DR3 pre-selection (`scripts/tic_select.py`, `scripts/tic_step2.py`), then TIC look-up by Gaia id: **488 red dwarfs** (`data/tic_raw.csv`) |
| Overlap | 353 of the 488 were already screened in the shared verdicts table (earlier planet runs). Of the other 135, 82 do have a TESS-SPOC light curve and were never searched (queued as a separate run; `data/qlp_coverage.csv`, `spoc_sectors > 0`), 7 coverage look-ups failed (unmeasured), and **42 have QLP light curves only** (`data/sample.csv`; T mag 11.1-13.0, 3,385-3,888 K) |
| Data | QLP full-frame light curves through the shared cache (`lccache`, source `qlp`): `KSPSAP_FLUX`, `QUALITY == 0`, via the column adapter `scripts/qlp.py` (no toolkit change) |
| Method | shared toolkit `tools/transit`, periods 0.5-100 days, gates `calibration/periodic_gates_v5.yaml` (unchanged); signals that reuse a stronger signal's dips (`dup_of`) are counted as copies, not candidates |
| Known-object lists | TOI list fetched 2026-11-26T02:34:21Z and CTOI list from the same cache day; period ratios n/m up to 10. **None of the 42 stars has a TOI or CTOI**, so there was no known planet to recover. QLP-only stars have no SPOC light curve and hence no SPOC TCE |

The 13 Gaia ids with no TIC match (probably Gaia DR2/DR3 id differences) were not searched.

## What happened (numbers from `data/numbers.json` and `data/injections.json`)

1. **Noise baseline (upside-down null, same 42 stars):** 15 upside-down peaks were vetted and none passed the other
   gates, so the frozen cutoffs (SDE 12.0 per season, 14.86 all data) stand for this sample.
2. **Above the cutoff:** 10 signals on 3 stars; none known, 1 a copy of a stronger signal, **9 new, 0 passed the
   cheap gates.** First failures: light not flat between dips 6, secondary eclipse 2, odd/even difference 1.
3. **What they are:**
   - **TIC 349575180** (0.67, 0.81, 1.75 d, ~400-550 ppm): the star brightens and fades every 0.1345 days, and the
     three "dip" periods are exactly 5, 6 and 13 times that spin period. These are echoes of a fast-spinning,
     spotted star, not transits; the light between "dips" is far from flat.
   - **TIC 349371056** (1.24, 0.95, 3.31 d, 0.15-0.23%): the star varies on 0.413 days; 1.24 d and 3.31 d are 3 and
     8 times that. The "dips" are also too long for this small star (duration check fails), and the TIC says
     neighbouring stars put about 3.6 times as much light into its pixels as the star itself.
   - **TIC 150165925** (100.0, 98.8, 50.2 d, 9-13% "deep"): only 2-6 events, uneven between observing seasons, and
     far too deep for a planet. This is the same ~100-day pattern seen on unrelated stars in other runs (an
     instrument effect), made worse here by a very crowded aperture (neighbours give ~10 times the star's light).
4. **Fake planets:** 40 planted (1-4 Earth radii, 0.5-30 d) in these same QLP light curves. **23 found above the
   cutoff, 15 of those passed the gates.** By group: 2-4 Earth radii under 5 days 14 of 14 found (8 passed);
   2-4 Earth radii at 5-30 days 4 of 8 (3 passed); 1-2 Earth radii under 5 days 5 of 10 (4 passed); 1-2 Earth
   radii at 5-30 days 0 of 8. Found fakes that were wrongly rejected failed: uneven seasons 4, flatness 3, one big
   event 1. The median red-noise value of found fakes was 1.6 (cutoff 3), so the flatness check is not the main
   problem on QLP data.

## What a negative here means (and doesn't)

No planet bigger than about 2 Earth radii on an orbit shorter than about 5 days hides in these 42 stars' QLP data
with a clean signal; about a third of such planets would still be wrongly rejected by the gates (8 of 14 passed),
and planets smaller than 2 Earth radii or on orbits longer than 5 days are often missed. This sample is better
covered than the northern one (31-44 sectors per star against 18-37), and more fakes were found (23 of 40 against
12 of 40).

Per-star results are in the shared verdicts table, sample `mdwarfs-south-cvz-faint-qlp` (run ids
`2026-11-26_mdwarfs-south-cvz-faint-qlp_f43b27` real, `..._cc5144` upside-down, `..._a61e7d` fake planets).

## Things this run learned

- **Spin-echo signals again:** TIC 349575180 gives signals at exactly 5, 6 and 13 times its 0.1345-day spin
  period and TIC 349371056 at 3 and 8 times its 0.413-day period. The rotation gate only tests P = spin period,
  so here the flatness gate did the work. Logged for the regression-gate scorecard (an n x spin-period check).
- **Seasons gate on QLP:** of 8 found-but-rejected fakes, 4 failed the uneven-seasons gate first; worth a look
  when the gates are next revised (logged, no gate changed).
- **Slow catalogue service:** MAST's TIC look-up by Gaia id ran at ~3 minutes per 100 ids; narrowing the Gaia list
  first (predicted T mag, absolute G) kept it to 15 requests.

## Files

| Path | What |
|---|---|
| `scripts/tic_select.py`, `scripts/tic_step2.py` | Gaia DR3 pre-selection, TIC rows by Gaia id |
| `scripts/sample.py` | drop stars already screened, keep QLP-only ones (`data/qlp_coverage.csv`) |
| `scripts/qlp.py` | QLP to toolkit column map (used by every script here) |
| `scripts/prefetch.py`, `scripts/srch.py`, `scripts/triage.py` | download, search (real and upside-down), vet peaks above SDE 12 |
| `scripts/analyse.py` | cutoffs, funnel, `numbers.json`, verdict rows (`analyse.py run data --record`) |
| `scripts/inject_run.py`, `scripts/record_inject.py` | 40 fake planets (`inject_run.py K 4 10 7`, K = 0-3) and their verdict rows |
| `scripts/toi_recovery.py` | known-TOI check (no TOI in this sample) |
| `data/*.jsonl.gz` | raw search, vetting and injection output |
| `provenance.json` | code version, inputs, cutoff file, packages |

Bulk light curves are not stored here: re-run `scripts/prefetch.py` (QLP via `lccache`) to regenerate them.
