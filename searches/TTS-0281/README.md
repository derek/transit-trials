# TTS-0281: Giant-sized dips on 65 stars with no TESS-SPOC light curve (Q-0126, slice 1)

**Result: no candidate. One signal rose above the upside-down cutoff and DIPLO's LEO-Vetter test ruled it out as a false alarm; no giant-sized dip rose above the cutoff.** Slice 1 searched 65 random stars read from MIT's QLP light curves only. Giant-sized planted fakes were kept well enough (46 of 60 reported, 95% range 64-86%) that a "none" means something for giants, but not for small planets.

## Idea and prediction (written before the run)
A giant planet (about 0.5% deep or more) is the kind of signal DIPLO keeps best, and stars with no TESS-SPOC (NASA 2-minute) light curve became readable in DIPLO 0.16.0 through QLP curves. **Prediction:** mostly nothing; a "none" counts only as far as planted giants come back; a star whose giant fakes mostly fail is unmeasured.
Note on the sample: the queue asked for "under two TESS-SPOC sectors". This slice used the clearer subset with **no** TESS-SPOC light curve at all (`data/sources.json`: QLP only); stars with exactly one SPOC sector are left for slice 2.

## What was done (`scripts/`, `data/`)
1. **Sample.** Four random 3x3 degree sky boxes in the TIC (MAST), dwarfs (logg 4-5, Teff 3800-7000 K), Tmag 10-12.5; the first 120 were checked with `hunt_kit.py sources`: 54 have TESS-SPOC, 66 only QLP. The 66 went through `tools/prefilter.py`: 1 already on a published list, 65 searched (`data/to_hunt.csv`, Tmag 10.5-12.5). None appears in an earlier search's data folder.
2. **Search:** `pipeline.search_star` on each QLP curve, real and upside-down (`data/search.jsonl`, `search_inv.jsonl`), then `periodic_gates_v11` cheap tests on every peak with SDE of at least 8 (`triage*.jsonl`).
3. **Cutoffs from the upside-down run** (`pipeline.null_cutoffs`, `data/numbers.json`): coherent 14.86, semi-coherent 12.0; 4 upside-down signals passed every other test.
4. **Planted fakes:** 60 giant fakes (8-15 Earth radii, 0.5-50 d) in these stars' own curves (`data/inject_all.jsonl`).
5. **Deep tests** (no TRICERATOPS, runbook rule 5) on the one signal above the cutoff (`data/deep_417449260.json`).
Toolkit: DIPLO 0.17.2, release commit `a58856ff74b462c035cce13fadcdd8be1f384814` (`hunt_diplo.py show`, source `pypi-latest`).

## Results
- Real signals that passed every cheap test: 5 (`data/numbers.json`); **one is above its cutoff: TIC 417449260**, 0.818 d, 647 ppm (about 3.7 Earth radii), SDE 15.7 vs cutoff 14.86. Deep tests: **LEO-Vetter flags it as a false alarm** (MES 6.9, chi 5.4), and the hold-out split is not decisive (the dip is 0.30 in the first half and absent in the second, S/N -1.1). No NASA full-frame report exists for it (MAST, fetched 2026-12-09T14:03Z). **Ruled out** (when in doubt, downgrade). TRICERATOPS not run: unmeasured, but moot after the LEO-Vetter failure.
- Giant-sized dips that fail only the size gate (leads by rule): 1 real (TIC 120721697, 9.76 d, SDE 8.2, below the semi cutoff of 12), 0 upside-down. Not above the cutoff, so nothing to follow up.
- **Planted giants:** the search found 56 of 60 (93%, 95% range 84-97%); 6 pass every cheap test, 40 fail only the giant-size gate G3 and would be reported as giant-sized leads, so 46 of 60 would show up (77%, 64-86%). 10 more fail other gates (G1 secondary, G1_oot, G3). Source `data/inject_all.jsonl`.

## Hunch
Hunch, not a finding: with 0 giant-sized real leads above the cutoff and about three quarters of planted giants reportable, giant planets are probably rare among these 65 stars, as expected for roughly 1 star in 100 (not measured here). A larger slice would test that.

## Suggested test improvements
None. (The 40 giant fakes that fail only G3_size are by design leads, not a weakness; the cost of 10 giants lost to other gates is a hunch on 60 trials.)

Sample caveat: stars were drawn from four sky boxes only, so they are not a uniform sample of the sky.
