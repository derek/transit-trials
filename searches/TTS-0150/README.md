# TTS-0150: Did the star itself dim when Gaia looked during a predicted dip? (Gaia B2, test N6 on every periodic case)

**Result:** Gaia DR4's dated brightness snapshots agree with TESS on all 10 cases where they could decide, and on
none do they contradict it. For 10 of the 24 periodic cases, Gaia caught the star at least once during a dip
predicted from the TESS schedule, and the star was dimmer by about the TESS depth or more, at more than 3 sigma:
the eclipsing stars Graze, Metronome, Stowaway and Trinity, Carousel's deep eclipse, the planet candidates Ember,
Goliath, Blaze and Sprint, and Sway. No case failed (a missing dip). The other 14 are *unmeasured*: either no Gaia
snapshot is surely inside a dip, or the dip is too shallow for single Gaia snapshots. Unmeasured is never a pass.
The three ruled-out cases kept as controls (Swing, Decoy, Stray) all came out unmeasured, so they say nothing
here. This is information only: test N6 is not yet an official vetting test, so no case changes tier.

Gaia B2 in the hourly ledger. DR4 became public on 2 Dec 2026; the snapshot list was fixed on 28 Nov
(`docs/gaia_dr4_n6_windows/`, before anyone had seen DR4).

## What was done

1. **Snapshot list (made before DR4):** `docs/gaia_dr4_n6_windows/n6_windows.csv` gives, for each of the 24
   periodic cases TTC-0001 to TTC-0025 (Solo has one dip and no period), every time Gaia was forecast to look at
   the star in 2014-2020, and labels each look *in_dip* only if it falls inside a dip for every timing the errors
   allow. Cases added after 28 Nov (TTC-0026 on) have no list yet and are not covered here.
2. **DR4 snapshots:** each star's Gaia DR4 epoch photometry from ESA's DataLink service
   (`scripts/ep.sh`, `data/epoch_photometry/`, one file per star; times in `data/fetched_utc.txt`), using the DR4
   ids from TTS-0148 (`searches/TTS-0148/data/dr4_ids.csv`; Coinflip's DR4 number differs from its DR3 one). All
   24 retrieved, 0 unmeasured for lack of data. A forecast look counts as present when a DR4 snapshot is within
   60 s of it: 60 to 133 of 72 to 149 forecast looks per star were found, 2,135 of 2,409 in all (89%). That is a
   little below the 94% (91-96%) seen when the forecasts were checked against DR3 on 28 Nov; snapshots with no
   usable G brightness are dropped first, which may explain part of it (not checked further).
3. **Test N6** (frozen 26 Nov 2026): in-dip snapshots against the normal brightness. Pass if the star shows at
   least 2/3 of the expected TESS depth at more than 3 sigma; fail if it shows under 1/3 at 3 sigma; otherwise
   unmeasured. `scripts/n6_all.py` does the same arithmetic as the 2 Dec runs on Ember, Goliath and Carousel,
   with one change decided before reading any result: the normal brightness (baseline) uses only snapshots that
   are outside every dip of the case, so an eclipsing pair's other eclipse never lowers it. The older baseline
   is computed too: both give the same answer on every signal (`n6_per_signal_baseline` in
   `data/n6_results.json`). Noise is the spread of the baseline snapshots (robust, from the median deviation).

## Results

Depths are how much dimmer the star was in the in-dip snapshots (Gaia G band) against the TESS depth expected at
those moments. Source: `data/n6_results.json`.

| Case | Dip | Snapshots surely in a dip (in DR4) | Gaia dimming | TESS expected | N6 |
|---|---|---|---|---|---|
| Graze (TTC-0001) | deep | 4 | 2.62 ± 0.23% | 2.82% | pass |
| Graze (TTC-0001) | shallow | 7 | 2.48 ± 0.17% | 2.44% | pass |
| Metronome (TTC-0002) | deep | 3 | 4.68 ± 0.07% | 4.27% | pass |
| Metronome (TTC-0002) | shallow | 2 | 4.11 ± 0.08% | 3.94% | pass |
| Stowaway (TTC-0003) | deep | 2 | 18.8 ± 0.4% | 5.7% | pass |
| Stowaway (TTC-0003) | shallow | 4 | 18.0 ± 0.3% | 4.0% | pass |
| Jitter (TTC-0004) | both | 0 | | | unmeasured (timing window wider than the eclipse) |
| Trinity (TTC-0005) | deep | 1 | 19.5 ± 0.1% | 18.7% | pass |
| Trinity (TTC-0005) | shallow | 8 | 14.15 ± 0.04% | 13.97% | pass |
| Carousel (TTC-0006) | deep | 1 | 1.49 ± 0.46% | 1.59% | pass |
| Carousel (TTC-0006) | shallow | 1 | 1.00 ± 0.46% | 0% (not yet eclipsing then) | unmeasured |
| Ember (TTC-0007) | transit | 1 | 2.88 ± 0.71% | 2.56% | pass |
| Duet (TTC-0008) | both | 0 | | | unmeasured (no snapshot surely in a dip) |
| Marathon (TTC-0009) | transit | 0 | | | unmeasured (no snapshot surely in a dip) |
| Swing (TTC-0010, ruled out) | transit | 0 | | | unmeasured (no snapshot surely in a dip) |
| Scorch (TTC-0011) | transit | 1 | 0.10 ± 0.05% | 0.04% | unmeasured (too shallow) |
| Pebble (TTC-0013) | transit | 0 | | | unmeasured (no snapshot surely in a dip) |
| Shadow (TTC-0014) | transit | 0 | | | unmeasured (no snapshot surely in a dip) |
| Blaze (TTC-0015) | transit | 1 | 0.31 ± 0.07% | 0.11% | pass (one snapshot) |
| Decoy (TTC-0016, ruled out) | transit | 1 | -0.09 ± 0.22% | 0.20% | unmeasured (too shallow) |
| Coinflip (TTC-0017) | transit | 2 | -0.22 ± 0.26% | 0.06% | unmeasured (too shallow) |
| Stray (TTC-0018, ruled out) | transit | 0 | | | unmeasured (no snapshot surely in a dip) |
| Sway (TTC-0019) | deep | 4 | 0.49 ± 0.13% | 0.46% | pass |
| Mask (TTC-0020) | deep | 0 | | | unmeasured (no snapshot surely in a dip) |
| Dusk (TTC-0021) | transit | 0 | | | unmeasured (no snapshot surely in a dip) |
| Outpost (TTC-0022) | transit | 1 | 0.32 ± 0.21% | 0.15% | unmeasured (too shallow) |
| Goliath (TTC-0023) | transit | 7 | 1.31 ± 0.02% | 1.13% | pass |
| Sprint (TTC-0024) | transit | 7 | 1.67 ± 0.14% | 1.21% | pass |
| Whisper (TTC-0025) | transit | 0 | | | unmeasured (no snapshot surely in a dip) |

**Already measured earlier on 2 Dec:** Ember, Goliath, Carousel (thread "Check our Zenodo cases with Gaia DR4",
PR #363) and Metronome, Trinity (wave 2, PR #366). This run measured them again from the same files as a cross-
check and got the same numbers; their verdict rows are not written twice. New verdict rows: 23 (19 cases), run
`2026-12-02_gaia-dr4-n6-cases_cc32e4`, test `gaia.dr4_in_transit`.

**What the passes mean, in plain words:**
- **Stowaway:** Gaia sees eclipses 3 to 4 times deeper than the TESS light curve. That is what the case expected:
  TESS's large pixels blend in a brighter neighbour 22 arcseconds away, which waters the eclipse down, while Gaia
  measures the star on its own (the case's "deblended" depth is 0.5 magnitudes). The snapshot nearest the middle
  of the deep eclipse is 0.42 magnitudes fainter, inside the 0.38-0.50 forecast. This is strong support that the
  eclipses are on this star.
- **Blaze:** one snapshot, about 4.7 sigma, and about 3 times the TESS depth expected at that moment (three
  snapshots near the dip edge, which do not count, are also 0.22-0.25% dimmer). A single snapshot can be a noise
  outlier, so this is weak support, not a confirmation.
- **Sprint:** came from Gaia's own candidate list, so Gaia seeing its dip is partly the same data that found it.
- **Sway:** the 28 Nov forecast expected this to be too shallow (2.6 sigma); with DR4's real snapshot noise the
  dip shows at 3.9 sigma.

**Pre-registered predictions scored** (`docs/gaia_dr4_predictions.md`, only the Status lines changed): Graze and
Stowaway confirmed; Dusk unmeasured; Blaze (0.31 ± 0.07% vs 0.2-0.3%) and Sprint (1.67 ± 0.14% vs 1.2-1.6%)
missed narrowly, each just above the top of its range and inside its own error bar.

## Limits

- Gaia's G band is bluer than TESS's; for eclipsing stars the depths can differ for that reason alone. N6 has no
  upper limit, so a deeper Gaia dip passes.
- Several passes rest on one or two snapshots (Trinity's deep eclipse, Carousel, Ember, Blaze).
- No control case could be measured, so this run says nothing about how often N6 would pass a dip that is
  really on another star. That calibration is ledger item Gaia B3 (scoring N6 on the settled-TOI answer key).
- Cases TTC-0026 to TTC-0041 have no forecast snapshot list yet (queued).

## Re-run

```bash
bash searches/TTS-0150/scripts/ep.sh dl EPOCH_PHOTOMETRY <dr4 ids>        # optional fresh download (ESA DataLink)
python3 searches/TTS-0150/scripts/n6_all.py docs/gaia_dr4_n6_windows/n6_windows.csv \
    searches/TTS-0148/data/dr4_ids.csv searches/TTS-0150/data/epoch_photometry out.json   # a few seconds
CODE_VERSION=... python3 searches/TTS-0150/scripts/record.py out.json     # verdict rows
```

## Suggested test improvements

None. (One observation for the N6 scoring in Gaia B3, not a suggestion: N6 passes on a single snapshot, as with
Blaze; B3 should report how often one-snapshot passes happen on known false positives.)
