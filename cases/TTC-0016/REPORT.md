# Search run 2 and the case of TIC 278139343: a clean negative

Written 26 Nov 2026. Copied from the original project report (a Claude Doc). Only formatting changed.

![Summary](figures/TIC278139343_summary.png)

*Left: the folded dip. Middle: where the dip comes from (red star) versus the target (black cross); grey points are individual sectors, and the magenta cross is NASA's 2021 offset. Right: the star's measured density (blue) against the density the dip shape implies (red band).*

## Bottom line

A fresh search of 3,821 red dwarfs found **no new planet candidate that survives**. This is a clean negative.

- The search shortlisted 234 signals. All of them failed the cheap screens; 76 had already been flagged by NASA's own pipeline (SPOC TCEs).
- One lead, **TIC 278139343** (6.2-day period, would have been about 1.8 Earth radii), failed only because NASA had flagged it once in 2021. It never became a TOI, so it was given the expensive tests on purpose. It failed two of them independently:
  - **Wrong star.** The dip sits on a star 160 times fainter, 23" away (8.6 sigma off target; best of 12 nearby stars). NASA's 2021 measurement points the same way.
  - **Wrong shape.** I measured the star's size myself. The dip's shape implies a star 4 to 100 times less dense than the measured 7.8 g/cm³, and a grazing path (b ≈ 0.99).
- **Most likely explanation:** two small stars eclipsing each other about 1,500 parsecs (roughly 5,000 light-years) behind our target, with each eclipse dimming that faint star by 16 to 25%.
- **False-alarm check:** I ran the same search and the same screens on all 3,821 light curves flipped upside down. Nothing survived.
- **Caveat:** this search is less complete than run 1. It recovered 12 of 24 known TOIs, against 52 of 58 in run 1, mainly because these stars have short observing seasons.

## What was searched

**Sample:** every red dwarf (TIC Teff below 3,900 K, radius below 0.6 Sun) with TESS-SPOC full-frame light curves in **10 to 19 sectors** (sectors 1 to 86). That is 3,821 stars and 49,692 light-curve files. Run 1 used stars with 20 or more sectors, so the two samples don't overlap.

**Method:** the same as run 1, so the results are comparable. I kept good-quality points in 15-minute bins and removed slow wiggles with a 12-hour running median. Then I folded each star at trial periods from 0.5 to 40 days and summed the evidence across observing seasons.

**Novelty lists used (downloaded 25 Nov 2026):** ExoFOP TOI list (8,175 rows), ExoFOP CTOI list (5,139), the NASA Exoplanet Archive, and all 342,199 SPOC TCEs (133 files).

## The cheap screens, in order

Every shortlisted signal goes through these automatic gates before any expensive test. The first gate it fails is logged (`data/gate_log.csv`). All gates live in one file (`scripts/gatelib.py`), so the code that was tested is the code that ran.

| Gate | Threshold | Removed (real data) | Removed (flipped data) |
| --- | --- | --- | --- |
| G0 search | SDE > 9; at least 2 seasons each giving > 15% of the signal; no season > 80%; peak contrast > 1.5; not a known TOI/CTOI/planet | 3,821 stars down to 234 | 3,821 down to 202 |
| G0b already flagged | no SPOC TCE at the same period (or 1/3 to 3x) | 76 | 57 |
| G1 total strength | SNR > 7 | 16 | 9 |
| G1 odd/even | alternating dips differ by < 3 sigma | 6 | 20 |
| G1 secondary | no dip at half-phase (< 3 sigma) | 59 | 44 |
| G1 flat outside transit | folded out-of-transit chi2/dof < 3 | 65 | 58 |
| G1 not starspots | rotation period not equal to P, 2P, P/2 | 0 | 0 |
| G1 not one fluke | no single event > 30% of the signal | 9 | 14 |
| G1 every season | 2 or more seasons, each SNR > 2 | 3 | 0 |
| G2 enough transits | 3 or more | 0 | 0 |
| G3 planet-sized | radius < 8 Earth radii | 0 | 0 |
| G4 duration fits the star | 0.25 to 2 times the expected duration | 0 | 0 |
| **Survivors** | | **0** (1 failed only G0b) | **0** |

**Each gate was made to fail once on purpose** (`scripts/test_gates.py`). For every gate, a fake signal that should fail it does fail it. Empty or missing inputs also fail rather than pass: no seasons, only one season, a missing value, or a missing star radius. Gates that removed nothing here (G2 to G4) are proven to work by those tests; earlier gates simply caught everything first.

## The false-alarm check (flipped light curves)

The whole pipeline, run on all 3,821 light curves flipped upside down, produced **zero** survivors. In flipped data a planet dip becomes a bump the search ignores, so anything found there is a false alarm by construction. Search, shortlist and every gate were identical, and vetting also used the flipped data.

- **The SDE number alone is not a safe threshold.** In flipped data the strongest peak per star reached SDE 984, and 202 stars beat the SDE > 9 cut. Most were flares or starspots turned into dips. The gates, not the SDE cut, are what keep false alarms out. This number was recomputed for this run, not copied from run 1.
- **Expected false alarms after all gates:** 0 seen in 3,821 flipped stars. That puts a rough 95% upper limit of about 3 per run of this size.
- **What this check cannot catch:** real astrophysical impostors, like the background eclipsing binary below. Those only show up in pixel and shape tests.

Raw output: `data/null_summary.json`, `data/gate_log_inv.csv`.

## The one lead: TIC 278139343, ruled out

TIC 278139343 shows a real, repeating 0.15% dip every 6.2016 days. But the dip comes from a faint background star, not from the target. The target is a red dwarf (G = 14.0, 84 parsecs away, Gaia DR3 5208248046606743168) with clean Gaia astrometry (RUWE 1.02). NASA's pipeline flagged it in its 2021 sector 1 to 39 run (TCE 278139343-01, MES 9.7). It never became a TOI and appears in no paper (ADS, SIMBAD: none).

| Test | Result | Verdict | Raw output |
| --- | --- | --- | --- |
| Light curve | 1,476 ppm deep, 1.9 h, SNR 14, 62 transits, visible in all 4 seasons | pass | `vet10.jsonl` |
| Pixels: where is the dip? | 19.0" SW of the target, 8.6 sigma, same direction in 21 sectors at different camera angles | **fail** | `diffcen.json` |
| Pixels: which star fits best? | Gaia DR3 5208246569137992192 (G = 19.0, 23.3" away). The target fits worse by chi2 192 (about 14 sigma) | **fail** | `hostfit.csv` |
| Control for the pixel test | a fake dip placed on the target is correctly found on the target | test works | `hostfit_injected_control.csv` |
| NASA's own offset (2021) | 23.7 ± 10.5" toward RA -17", Dec -16.5", pointing almost exactly at that star | agrees | SPOC TCE file |
| Star size, my own (2MASS Ks + Gaia parallax) | radius 0.423 ± 0.013 Sun, mass 0.417, density 7.8 ± 0.7 g/cm³ (matches the catalogue) | measured | (`star_samples.npy`, not committed) |
| Density implied by the dip | 0.08 g/cm³ (68% range 0.05 to 2.1); impact parameter b = 0.99 (grazing) | **fail** | `fit_278139343.json` |

**Faint-neighbour limit.** The pixel fit tells apart stars about 7" or more from the target. The nearest neighbour (G = 19.9 at 6.6") was rejected at chi2 18.5 in the control test. Anything closer than about 5" would blend with the target and needs sharper imaging; it doesn't matter here, because the dip is clearly off-target.

**What the faint star probably is.** It is about 1,500 parsecs away (parallax 0.68 ± 0.17 mas), roughly 17 times farther than our target, and moves in a different direction. So it's not a companion. To make 0.15 to 0.23% of the blended light disappear, it must lose 16 to 25% of its own light each time. A planet cannot block that much of a star like this; even a Jupiter would block only about 4%. So it is almost certainly two red dwarfs eclipsing each other, with a true period of 6.2 or 12.4 days. It also sits about 1 magnitude above a single star of its colour, as an equal pair would, though its distance is uncertain.

## How complete the search was

This run recovered **12 of 24** known TOIs among its stars (excluding false positives, periods 0.5 to 40 days), against **52 of 58** in run 1. So a negative here is weaker than a negative in run 1 would be. The misses fall into three groups:

- **Long periods on stars with short seasons.** The scoring blanks the top 300 trial periods. For a star whose longest unbroken stretch is one sector, that switches off everything above about 28 days. TOI 5575.01 (32 d, 15% deep) and TOI 2257.01 (35 d) were missed this way.
- **Extra planets in multi-planet systems.** The search keeps only five peaks per star. TOI 2267 (three planets, 2.0 to 3.5 d) was not recovered at all.
- **Marginal signals.** Several misses have an expected SNR of only 11 to 18 in this data (TOI 6245.01, 5716.01, 6714.01).

Raw output: `data/recovery_toi.csv`.

## Process changes

See [`PROCESS_NOTES.md`](PROCESS_NOTES.md) for every gate, threshold and changed step, with reasons.
