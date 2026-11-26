# Faint red dwarfs near the north ecliptic pole, with MIT Quick-Look light curves (clean negative)

**In plain words:** the previous hourly run searched 92 faint red (M) dwarfs near the north ecliptic pole but had
to skip 48 more, because NASA's own pipeline (TESS-SPOC) never made light curves for them. A second team at MIT
makes light curves for many more stars (the "Quick-Look Pipeline", QLP). All 48 skipped stars have QLP light
curves with 18-37 months of TESS data each, so this run searched them. Every strong signal turned out to be the
star itself (spots on a fast-spinning star, or a pair of stars eclipsing each other) or the ~100-day instrument
pattern seen in other runs. **No new planet candidate.**

Run 26 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an hourly search.

## What was searched

| | |
|---|---|
| Sample | the 48 stars of `searches/mdwarf-north-cvz-2026-11-26/data/no_spoc_lightcurve.csv` (copied to `data/sample.csv`): TIC red dwarfs, 3,420-3,900 K, T mag 11.4-13.0, within 10° of the north ecliptic pole |
| Overlap | verdicts table: these 48 had only an `unmeasured` row (no light curve) from the earlier run; no other run had searched them |
| Data | QLP full-frame light curves through the shared cache (`lccache`, source `qlp`): `KSPSAP_FLUX` (QLP's corrected flux), `QUALITY == 0`. All 48 have data (18-37 sectors, `data/qlp_coverage.csv`) |
| Method | shared toolkit `tools/transit`, periods 0.5-100 days, gates `calibration/periodic_gates_v4.yaml` (unchanged). The toolkit reads only TESS-SPOC column names, so `scripts/qlp.py` renames the QLP columns and hands them to it; no toolkit code was changed |
| Known-object lists | TOI list fetched 2026-11-26T02:34:21Z, CTOI list 2026-11-26T02:34:22Z, SPOC TCEs from the cache; period ratios n/m up to 10. None of the 48 stars has a TOI, CTOI or TCE |

## What happened (numbers from `data/numbers.json` and `data/injections.json`)

1. **Noise baseline (upside-down null, same 48 stars):** 37 upside-down peaks above SDE 12 were vetted; none
   passed the other gates, so the frozen cutoffs (SDE 12.0 per season, 14.86 all data) stand for QLP data too.
2. **Above the cutoff:** 33 signals on 10 stars, all new (no NASA list has these stars). **0 passed the cheap
   gates.** First failures: light not flat between dips 16, secondary eclipse 12, odd/even difference 5.
3. **What they are:**
   - **Spinning, spotted stars:** TIC 230079652 (0.548 d), TIC 233743379 (0.527 d), TIC 219097107 (0.530 d):
     the "dip" period equals the star's own spin period, and the light between dips is far from flat. Their
     longer-period signals (5.8-7.1 d) are leftovers of the same spin pattern (light not flat, uneven seasons).
   - *(Update 2026-11-26: a follow-up, [`../close-binary-check-qlp-2026-11-26/`](../close-binary-check-qlp-2026-11-26/), found these three are not eclipsing binaries but one smooth brightness wave each, most likely starspots.)*
   - **Probably pairs of stars:** TIC 233580770 (0.743 d, about 0.7% deep) and TIC 233075746 (0.833 d, about
     0.15%) both show a second dip half an orbit later (secondary eclipse) and a brightness wave at exactly
     half the period, which is what two stars orbiting close together do. TIC 353873238 (0.96 d, 650 ppm) also
     fails the secondary-eclipse check. These may be unlisted eclipsing or tidally stretched binaries; a VSX
     look-up timed out this hour, so this was not checked (queued as a lead below).
   - **The ~100-day instrument pattern:** TIC 441760455 (100.1 d and 80.0 d, 5-8% "deep"), TIC 376849566
     (100.0 d), TIC 229749275 (98.8 d), TIC 229612885 (95.1 d): few events, odd/even differences, uneven seasons,
     and some far too deep for a planet. This is the same ~100-day signal seen on unrelated stars in other runs.
4. **Fake planets:** 40 planted (1-4 Earth radii, 0.5-30 d) in these same QLP light curves. 12 found above the
   cutoff, 11 of those passed the gates. By group: 2-4 Earth radii under 5 days, 9 of 11 found (8 passed);
   2-4 Earth radii at 5-30 days, 2 of 11; 1-2 Earth radii, 1 of 18. The gates do not wrongly reject planets
   here (only 1 found fake failed a gate), but the search only sees fairly big planets on short orbits around
   these faint stars.

## What a negative here means (and doesn't)

No planet bigger than about 2 Earth radii on an orbit shorter than about 5 days hides in these 48 stars' QLP
data with a clean signal; smaller or longer-period planets could easily be missed (see the fake-planet numbers).
No known candidate exists in this sample, so there was no known answer to recover. Unlike the TESS-SPOC runs, the
flatness check did not reject the fake planets here (median red-noise value 1.6 against a cutoff of 3), so this
negative does not hinge on that known weakness.

Per-star results are in the shared verdicts table, sample `mdwarfs-north-cvz-faint-qlp` (run ids
`2026-11-26_mdwarfs-north-cvz-faint-qlp_39b2aa` real, `..._52f72b` upside-down, `..._8851f0` fake planets).

## Things this run learned

- **QLP light curves work with the shared toolkit and its frozen v4 cutoffs**: the upside-down null on QLP data
  stayed below the cutoffs, and the gates passed 11 of 12 found fake planets. QLP's corrected flux removes slow
  spot patterns, which helps the search, but fast spinners (under ~1 day) still come through.
- **The toolkit should accept `source='qlp'` itself** (a column-name map like `scripts/qlp.py`, with a test),
  so later runs don't need an adapter. Not done here because search/vetting code is frozen until the
  regression gate is merged.
- **Lead for a binary-star check:** TIC 233580770 (0.7432 d) and TIC 233075746 (0.833 d) look like close
  binaries; check VSX/Gaia and, if unlisted, they belong in an eclipsing-binary run.

## Files

| Path | What |
|---|---|
| `scripts/qlp.py` | QLP to toolkit column map (used by every script here) |
| `scripts/prefetch.py`, `scripts/srch.py` | download and search (real and upside-down; `srch.py K 4`, K = 0-3, run in `data/`) |
| `scripts/triage.py` | vet every peak above SDE 12 with the v4 gates |
| `scripts/analyse.py` | cutoffs, funnel, `numbers.json`, verdict rows |
| `scripts/inject_run.py`, `scripts/record_inject.py` | 40 fake planets and their verdict rows |
| `scripts/toi_recovery.py` | known-TOI check (no TOI in this sample) |
| `data/*.jsonl.gz` | raw search, vetting and injection output |
| `provenance.json` | code version, inputs, cutoff file, packages |
