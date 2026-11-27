# Re-vetting 8 undecided NASA candidates (26 November 2026)

*Vetting of public data. Done by Claude (model `claude-opus-5-5`) for Derek Gathright. Nothing has been submitted anywhere.*

This follows the [TOI-7871.01 re-vet](../../cases/TIC279475441/REPORT.md) with the same tests on the rest of its shortlist.

## The short version

| Candidate | Star | If it is a planet | Verdict | Why | What would settle it |
|---|---|---|---|---|---|
| [TOI-7761.01](../../cases/TIC45636452/REPORT.md) | Sun-like, 336 pc | | **Ruled out: a pair of stars** | Gaia measured the star orbiting a companion of 0.6+ solar masses, on the dip's 26.7-day period | Settled |
| [TOI-7555.01](../../cases/TIC307036187/REPORT.md) | G subgiant, 642 pc | | **Ruled out: wrong star** | The dip is on a faint star 12" away, which would need a 10% eclipse | Settled |
| [TOI-7552.01](../../cases/TIC235057120/REPORT.md) | K dwarf, 116 pc | 1.6-1.8 Earth radii, 13.2 days | **Survives every vetting test** | On target, right shape, Gaia rules out a star orbiting it; FPP 0.07-0.09 | One ground-based transit light curve plus a high-resolution image |
| [TOI-7766.01](../../cases/TIC384482338/REPORT.md) | Swelling Sun-like star, 874 pc | 13.9 Earth radii, 3.7 days | **Survives every vetting test** | On target, right shape, no tidal stretching (under ~30 Jupiter masses); FPP 0.06-0.09 after our tests | Two or three spectra (planet or brown dwarf), and imaging |
| [TOI-7900.01](../../cases/TIC177037840/REPORT.md) | Sun-like, 387 pc | 2.9 Earth radii, 11.2 days | Not settled | Light curve fine, but too shallow for the pixel test to place it | A ground-based transit light curve |
| [TOI-7879.01](../../cases/TIC237926599/REPORT.md) | F/G dwarf, 515 pc | 4.6 Earth radii, 11.2 days | Not settled | A faint star 8" away could be the source (10% eclipse); FPP 0.54-0.60 | A ground-based transit light curve (8" is easy from the ground) |
| [TOI-7737.01](../../cases/TIC238334463/REPORT.md) | F subgiant, 1,555 pc | 17-18 Earth radii, 6.2 days | Not settled | On target, but a near-grazing body that big could be a small star; FPP 0.24-0.67 | Spectra |
| [TOI-7673.01](../../cases/TIC25154148/REPORT.md) | K giant, 622 pc | 13 Earth radii, 27.5 days | Not settled | The 14-hour dip needs a giant host, which points to the target, but the pixel test fails its own check here and there is a weak second-dip hint | A ground-based light curve or imaging; spectra |

**Two of eight are false positives, two survive every vetting test, four stay open.** None is validated: validation needs a
false-positive probability under 1.5% and, in practice, a sharp image. Every remaining question needs a telescope.

## How the 8 were chosen

From NASA's list of 5,322 undecided candidates (TFOPWG PC or APC; list fetched 2026-11-26 02:34 UTC): signal-to-noise over 25,
8+ TESS sectors, TESS magnitude under 12.5, period under 30 days, and no follow-up on ExoFOP. 13 passed; TOI-7871.01 was done
already. We dropped TOI-1190.01 and TOI-1351.01 (the ExoFOP notes already call them a blended binary and a spectroscopic
binary, although their follow-up counts are zero), TOI-7639.01 (in two papers), and TOI-7710.01 (206 ppm on a variable star).
The ADS full-text search found no paper on any of the 8.

## Tests run on each

The full transit-trial set, cheapest first:

1. **Already known?** TOI, CTOI, NASA detections and variable stars within 10 arcminutes at period ratios up to 10; ADS.
2. **Gaia first:** published orbits at the transit period (killed TOI-7761.01 in one query), the two Gaia gates validated
   on settled TOIs (eclipsing-binary neighbour, speed scatter), and the speed-scatter mass limit.
3. **Light curve:** two pipelines where available, odd/even, second eclipse at phase 0.5 and anywhere else, held-out sectors.
4. **Shape:** our own star size and density from Gaia, a free-density transit fit, and a scan over host density plus
   "what if a companion star hosts it" fits.
5. **Pixels:** difference images, every Gaia star within 100" fitted as the source, with two controls (a fake dip on the target
   and on a neighbour must come back where it was put). A pixel pass needs both controls to work.
6. **Neighbours:** every star bright enough to cause the dip, by pixels or by its own light curve.
7. **Egg-shape (tidal) test** where the period is short enough.
8. **LEO-Vetter**, with fake signals that must be flagged; **TRICERATOPS**, three runs each.

Each case report has a column asking, for every test, whether an eclipsing pair of stars would also pass it.

## What changed in the process

See [PROCESS_NOTES.md](PROCESS_NOTES.md). The main lessons:

- **Check Gaia's orbits first.** It caught an eclipsing binary that every light-curve test, including LEO-Vetter, passed.
- **The pixel test's controls matter.** With white-noise error bars, fake dips put on the target came back on faint
  neighbours. The test now uses noise measured from the data, and counts as unmeasured when the target control fails.
- **One sector can dominate a pixel fit.** Check the per-sector numbers.
- **A dip's length can rule out a neighbour** the pixels can't separate: a 14-hour dip needs a giant.
- **Read the ExoFOP notes,** not just the follow-up counts.

## Files

- Each case: `cases/TIC<id>/` with `case.yaml`, `REPORT.md`, `numbers.md` (every number and its source file), `data/` and a figure.
- `scripts/`: one script per test (generalised from the TOI-7871.01 re-vet; they also import `companion_gates.py` and
  `patch_triceratops.py` from `cases/TIC279475441/scripts/`). Light curves and pixel cut-outs came through the shared
  cache (`lccache`) and stay on local disk; rerun `s_prep.py` and `s_pix.py` to regenerate them.
- `targets.json`: the 8 TOIs as listed on 2026-11-26. `provenance.json`: code, inputs and model.
- Verdicts table: run `2026-11-26_toi-revet-batch_e10b1e` (74 rows, sample `toi-revet-batch`), written by `scripts/write_verdicts.py`.
- `make_reports.py`: writes each case's REPORT.md from its case.yaml.
