# Giant-planet gates: building and checking `giant_gates_v1` (27 Nov 2026)

**In plain words:** our cheap checks (gates) for repeating dips were built for small planets. One of
them, the size gate G3, throws out anything bigger than 8 Earth radii, because in a small-planet search a dip that
big is nearly always two stars eclipsing each other, and a real giant planet is usually already a NASA candidate.
The Gaia candidate check found two giant-sized dips that NASA never listed and that failed nothing but that size
gate. So giant planets now get their own gate set, `calibration/giant_gates_v1.yaml`: identical to the small-planet
set (`periodic_gates_v6`), except the size must be **between 8 and 22.4 Earth radii**. The upper end is about 2
Jupiter radii, the size of the largest known planets; anything bigger on the target is a star. The two sets split
signals by size, so no signal can pass both.

The file was registered (frozen) before it was scored on anything below (process guide, lesson 19).

## Answer key: settled NASA TOIs (`scripts/answer_key.py`)

Rules written down before scoring: TOIs whose TFOPWG disposition is a confirmed or known planet (CP, KP) or a false
positive (FP), TOI size 8-22.4 Earth radii, period 0.5-20 days, one TOI per star, 60 of each drawn at random
(seed 2026) from those with a TESS-SPOC light curve (19 drawn stars had none and were skipped). Each signal was
measured at its TOI period with the shared toolkit (`vet.measure`) and judged by every quality gate (the
"already known" gates and the search-score gate are skipped: the signal is given, not searched).

| | giant_gates_v1 | periodic_gates_v6 (small-planet set) |
| --- | --- | --- |
| Known giant planets kept (of 60) | **24** | 2 |
| False positives caught (of 60) | **49** | 56 |

Source: `numbers.json` from `data/answer_key.jsonl`.

- **Why planets are lost:** first failures of the 36 lost planets: flatness between dips (G1_oot) 20, a second eclipse
  (G1_sec) 8, size 2, odd/even 2, spin 2, one season 1, one dip dominates 1. Hot Jupiters are hot and close to their
  stars, so TESS can see their light change around the orbit and their own eclipse behind the star; the small-planet
  limits on both were not built for that. This is the next thing to fix (a `giant_gates_v2` developed on half of the
  answer key and scored on the other half), not loosened here.
- **False positives that pass (11):** at least 4 are known to be on a neighbouring star (centroid offsets, NEB). Cheap
  light-curve gates cannot see that by design; the pixel test in the deep tests is there for it. 5 others are faint
  QLP-only stars, one a possible brown dwarf, one an eccentric eclipsing binary (`numbers.json`, `fps_passing`).
- For comparison, the small-planet set keeps 40-45% of settled small planets (lesson 19); this set keeps 40% of giants.

## Gaia candidate check, judged again (`scripts/regate_gaia.py`)

Every signal of `searches/gaia-transit-candidates-2026-11-27` (same measurements, same cutoffs, same copy rules),
judged with `giant_gates_v1`:

- Real light curves: 58 signals, **2 pass**: TIC 93622019 (2.12391 d, 15.4 Earth radii by the gate's own
  estimate) and TIC 445886244 (1.47422 d, 11.0).
- Upside-down light curves: 39 signals, **0 pass**.

Both had already been through the deep tests (`searches/gaia-transit-candidates-2026-11-27/data/deep_info/`):
TIC 93622019 is not ruled out by any of them (TRICERATOPS FPP 0.022-0.062 over three runs, nearby-star part about 0);
TIC 445886244 has its shape test unmeasured and TRICERATOPS FPP 0.39-0.55 with NFPP 0.12-0.37. Verdict rows: run
`2026-11-27_gaia-dr3-transit-candidates-giant-regate_a9b6e4`.

## Tests

`tests/test_giant_gates_go_red.py`: a clean giant signal passes this set and fails the small-planet set only on
size; every gate goes red when its input is broken; sizes 6, 7.9, 22.5 and 55 Earth radii fail; a missing star size
or depth never passes; with the size gate switched off a star-sized eclipse wrongly passes (mutation canary).

## Limits

- Passing these gates does not make a giant planet: a brown dwarf or a very small star is the same size. Radial
  velocities decide.
- 60 + 60 settled TOIs is a small answer key; one-signal-per-star TOIs only.
- The search-score cutoff (G0_stat) is copied from `periodic_gates_v6`; every search must still run its own null.

## Re-run

```bash
python3 scripts/answer_key.py        # ~20 min on 4 cores, light curves through lccache
python3 scripts/regate_gaia.py
TT_MODEL=<model id> python3 scripts/summarise.py --record
```
