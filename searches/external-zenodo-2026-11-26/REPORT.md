# Independent check of two amateur planet claims (Zenodo)

Date: 2026-11-26. Requested by Derek. This was a test of what other people found. The two stars have case pages (`cases/TIC402710280/`, `cases/TIC4206066/`) marked "Reported by others". Nothing was sent to the authors or submitted anywhere. Results are in the shared verdicts table under sample `external-zenodo`, run `2026-11-26_external-zenodo_d6f9b9`.

| Claim | Record | Our verdict |
| --- | --- | --- |
| TIC 402710280.01: 36.34-day sub-Neptune, 3.75 Earth radii | [zenodo 23390317](https://zenodo.org/records/23390317) (R. Vora, 15 Oct 2026) | **Passes every test.** Still a candidate, not a confirmed planet. |
| TIC 4206066: 3.18-day signal, 1.4 Earth radii | [zenodo 22967456](https://zenodo.org/records/22967456) (P. Rabtsevich, 25 Sep 2026) | **Undecided.** The dip is real, but it fails two of our tests. |
| TIC 4206066: 11.13-day signal, about 2.1 Earth radii | same record (called "tentative") | **Undecided, but stronger than the author claimed.** New data confirm it. |

![summary](figures/summary.png)

## In plain words

**Candidate 1 (TIC 402710280)** holds up. We measured the star's brightness ourselves from the raw TESS images instead of using the author's numbers, and found the same four dips at the same times with the same depth.
- Two of the four transits were checked with NASA's own light curves, which came out after the paper was written.
- The dip's shape implies a star of the same density that we measured from Gaia, so the object crosses a normal star of the right size. Nothing in the data points to a grazing eclipsing binary.
- There is no dip halfway around the orbit, and no dip at any shorter period.
- The pixels put the dip on the target.
- No known asteroid was nearby at any of the transits.
- It beats our "upside-down" noise test, and two independent automatic vetters (LEO-Vetter and TRICERATOPS) both pass it.
- We also reproduced the author's odd finding that the transits arrive up to about half an hour early or late.

It stays a candidate because nobody has yet taken a sharp image to rule out a star hiding within about 1 arcsecond.

**Candidate 2 (TIC 4206066)** is real but not clean.
- The best news is a genuine forward test: TESS imaged this star again in November 2026 (Sector 110), after both the paper and NASA's listing. Both signals show up there at the predicted times.
- Two of our tests still fail for the 3.18-day signal:
  1. **Pixels:** in one sector (98), the dip looks centred about 11 arcseconds north of the star. The other three sectors don't show this, and the only star in that direction is far too faint to cause a dip this deep. So this is probably a quirk of that sector, but by our rules it is a fail until explained.
  2. **Noise test:** on our own photometry, the signal's search score (18.8) is a bit below the best score that pure noise reached when we flipped the light curve upside down (21.5).
- TRICERATOPS gives a false-positive chance of 2.5 to 3%. Our cutoff for "validated" is 1.5%, and the author agrees it isn't validated.

Both signals were also listed by NASA's TESS team as official candidates on 6 Nov 2026 (TOI-7930.01 is the 11.13-day one and TOI-7930.02 the 3.18-day one). The author's record (25 Sep) came first.

## Where we agree and disagree with the authors

### TIC 402710280.01

| Quantity | Author | Ours | Agree? |
| --- | --- | --- | --- |
| Period | 36.33986 d | same (no other period fits) | yes |
| Depth | 2092 ± 47 ppm | 1938 ± 69 ppm in our photometry, no dilution correction (about 2050 after the catalogue's 6% contamination) | yes |
| Radius ratio Rp/R* | 0.0421 | 0.0405, or 0.0417 after the dilution correction | yes |
| Impact parameter b | 0.22 (+0.20/−0.15) | 0.31 (0.11 to 0.56) | yes |
| Star density from the transit | 1.57 ρ☉ | 1.45 (0.98 to 1.68) ρ☉ | yes |
| Star density measured from Gaia | 1.61 ± 0.38 (catalogue) | 1.43 (1.13 to 1.79), from our own L, Teff and mass | yes (0.05σ apart) |
| Duration | 5.27 ± 0.05 h | 5.27 h | yes |
| Planet radius | 3.75 ± 0.22 R⊕ | 3.72 (3.49 to 3.95), about 3.8 after dilution | yes |
| Timing residuals (O−C) | +4, −23, +7, +36 min | +4, −20, +4, +37 min | yes, reproduced |
| Odd/even | not informative (1 odd event) | 0.6σ, also weak | yes |
| Phase-0.5 eclipse | none, < 77 ppm (3σ) | none; −190 ± 69 ppm, which is a brightening at a sector edge, not a dip | yes |
| Shorter periods (P/2 to P/5) | excluded at ≥ 18.6σ | excluded at ≥ 27σ | yes |
| TRICERATOPS FPP | 0.003 ± 0.004 | 0.0044, 0.0093, 0.0048 (3 runs) | yes; below 0.015 |
| Centroid | 1.5″ ± 1.3″ | target is the best of 35 Gaia stars; our centroid is noisier (6.4″ ± 3.2″) | broadly yes |

New things we added:
1. **NASA's light curves for Sectors 100 to 103** (QLP) didn't exist when the paper was written. They show the Sector 100 and 102 transits at the author's times. The Sector 102 dip in QLP is shallower (1601 ± 91 ppm) than in our photometry (1952 ± 89 ppm) or the author's (2053 ± 91 ppm). QLP's other aperture columns vary too, so we read this as a QLP aperture or background issue, not a change in the star.
2. **Sector 66**, which the author excluded because of scattered light. Our photometry finds a dip of 1750 ± 312 ppm at the predicted time, 12 minutes early. The window is messy, so it is consistent but weak. The author was right to leave it out.
3. **Gaia radial velocities** rule out any companion heavier than about 14 Jupiter masses on the transit orbit. That excludes a small star eclipsing the target itself.
4. **Old photographic plates** were not useful here. The star has moved only 2 to 3 arcseconds since 1979, so it still covers its own old position.
5. **The faint neighbour 3.1 to 3.6 arcseconds away** (G = 16.2) is too close to separate in TESS pixels. We did not redo the author's test that rules it out by the dip's shape. That test, plus sharp imaging, is what would close it off.

No newer TESS data covers a predicted transit yet. The transit predicted for Sector 103 falls in a data gap, as the author said. The next chance is Sector 114, on 19 February 2027.

### TIC 4206066, 3.18-day signal

| Quantity | Author | Ours | Agree? |
| --- | --- | --- | --- |
| Period | 3.182785 d | same, and the predicted times hold in Sector 110 | yes |
| Depth | about 500 ppm | 457 ± 42 (our photometry), 481 ± 35 (QLP), 469 ± 43 (SPOC 30-min), 453 ± 55 (SPOC 2-min) | yes |
| Star radius and mass | 0.623 R☉, 0.606 M☉ | 0.623 ± 0.019 R☉, 0.606 M☉ (same method) | yes |
| b | 0.35 | 0.43 (0.13 to 0.78) | yes |
| Transit density vs star | ≲ 3.6 ρ☉ | 2.35 (0.82 to 3.12) vs 2.51 ρ☉ | yes |
| Planet radius | 1.4 ± 0.1 R⊕ | 1.45 (1.36 to 1.57) R⊕ | yes |
| Odd/even | "agree" | 2.9σ in our photometry, 2.1σ in QLP, 1.4σ in SPOC 30-min, 0.35σ in 2-min. Just under our 3σ cutoff. | mostly |
| Secondary eclipse | −20 ± 32 ppm | 9 ± 42 ppm | yes |
| Shorter periods | | excluded at ≥ 10.7σ | |
| Centroid | (+5, 0) ± 3″, about 2σ | (+8.7, +8.7) ± 5.2″, 2.4σ | similar lean |
| Pixel host fit | not done | **a G = 18.7 star 11″ north is preferred by Δχ² = 77**, all from Sector 98 | new concern |
| Can that star make the dip? | stars that could are ≥ 43″ away | No. Even a total eclipse of it gives at most about 410 ppm, below the observed 460 to 480. TRICERATOPS also gives it zero possible depth. | yes |
| TRICERATOPS FPP | 0.03 to 0.04 | 0.025, 0.030, 0.027; NFPP 0 | yes; above 0.015 |
| Gaia | RUWE 1.21, elevated RV scatter (p = 4×10⁻⁵) but below the cut | RUWE is at the 55th percentile of similar stars. RVs exclude any companion above about 8 Jupiter masses on this orbit. | yes |
| **Sector 110 (new)** | predicted 8 or 9 transits | first half of the sector is out: 3 usable transits, 410 ± 98 ppm at the predicted times (about 4σ) | **confirmed** |

How we tested the pixel result: we injected a fake dip of the real size onto the target at six other times. Each time, the fit preferred the target by between 5 and 62. Fake dips placed on the 11″ star were preferred on that star by 42 to 64, but mostly through Sectors 6 and 32, not 98. The real signal behaves like neither case: Sector 98 alone pulls it north (+87), while Sectors 6 and 32 lean to the target. Our best reading is a Sector 98 systematic (that sector is unusually long, about 50 days), but this is not proven.

### TIC 4206066, 11.13-day signal (the author's "tentative" one)

| Quantity | Author | Ours |
| --- | --- | --- |
| Significance | about 3σ, post hoc | SNR 18 in our photometry with 9 transits; LEO-Vetter MES 16.3; NASA's QLP SNR 30.6 |
| Depth | about 1000 ppm | 1076 ± 59 ppm; QLP 931 ± 74 |
| Radius if on the target | about 2.2 R⊕ | 2.14 (2.01 to 2.37) R⊕ |
| **Sector 110 (new)** | predicted 3 transits | 2 in the first half: 1301 ± 171 ppm (about 7.6σ) at the predicted times. **Confirmed.** |
| Pixels | (+1, −1) ± 3″ | target is the best of 14 stars, by Δχ² = 100 |
| Transit density | | 10 (2.7 to 16) vs 2.5 ρ☉: 1.2σ high, meaning a short duration (moderately grazing, or a slightly eccentric orbit) |
| Odd/even | | 2.9σ, but only 2 odd events |
| TRICERATOPS FPP | | 0.08 to 0.10, above the cutoff |
| Noise test | | 19.9 vs the upside-down maximum of 21.5: fails narrowly |

## Test checklist (process guide step 5 and step 7)

Pass, fail or info for each signal: A = TIC 402710280 at 36.3 d, B = TIC 4206066 at 3.18 d, C = TIC 4206066 at 11.13 d. The last column says whether a background eclipsing binary would also pass the test. Tests where it would aren't evidence against a blend.

| Test | A | B | C | Would a background binary also pass? |
| --- | --- | --- | --- | --- |
| Not already known (TOI/CTOI/TCE, lists fetched 2026-11-26 02:34 UTC) | not a TOI or CTOI; no SPOC TCE | TOI-7930.02 since 6 Nov | TOI-7930.01 since 6 Nov | n/a |
| SNR > 7 | 28 | 10.9 | 18 | yes |
| Odd/even < 3σ | 0.6 (weak) | 2.9 | 2.9 (weak) | partly |
| Secondary < 3σ | pass | pass | pass | yes |
| Shorter periods excluded | ≥ 27σ | ≥ 10.7σ | ≥ 17.7σ | yes |
| Transits ≥ 3 | 5 | 30 | 9 | yes |
| Our own star vs transit density | 0.05σ | 0.13σ | 1.2σ | **no** |
| Not grazing | 0% grazing | 0% | 3% | **no** |
| Newer or independent data | QLP S100/S102 (new reduction) | S110 (new data) | S110 (new data) | yes |
| Pixels: target is the best host | pass | **fail** (S98) | pass | **no** |
| Faint-neighbour limit | 3″ star open (author's shape test) | 11″ star too faint | pass | **no** |
| LEO-Vetter, all data | pass | pass | pass | partly |
| TRICERATOPS FPP < 0.015 | 0.006 | **0.027** | **0.088** | **no** |
| Gaia RUWE and image flags | normal | normal | normal | yes |
| Gaia RV companion limit | < 14 MJup | < 8 MJup | < 12 MJup | yes |
| Old plates | not informative | weak, nothing seen | weak | **no** |
| Asteroids (SkyBoT) | none at all 5 events | n/a (30 events) | n/a | **no** |
| Null: beats the upside-down maximum | 53.3 > 45.0 | **18.8 < 21.5** | **19.9 < 21.5** | yes |

Go-red checks: LEO-Vetter caught every fake we fed it (empty data, unequal odd/even, secondary, V-shape and a 3% eclipse) for all three signals. The empty case raised an error, which we count as unmeasured, never a pass. The pixel test recovered a fake dip on the target and a fake dip on the neighbour. The Gaia RV test was checked against a 0.1 M☉ companion, which it must exclude.

## Caveats

- Our photometry uses a simple circular aperture on 15×15-pixel cutouts. It is a third, independent reduction, not a better one. We report depths without correcting for dilution, so A's depth is about 6% low for that reason.
- Our noise test compares the claimed period with the flipped light curve's best score over the whole period range (A: 1 to 60 d; B and C: 0.6 to 20 d). That is stricter than how the authors tested. B and C fail it narrowly. B, at least, survives anyway because NASA's QLP search found it blind and Sector 110 confirmed it.
- The MCMC chains ran about 10 to 13 autocorrelation times after burn-in. The medians are stable, but the outer ranges are approximate.
- Sector 110 data cover only the first spacecraft orbit (4345.5 to 4358.3 BTJD). The second half was not yet in TESScut.

## AI disclosure

The analysis code and this report were written by Claude Code (claude-opus-5-5) at Derek's request. The numbers come from the files in `data/` (see `numbers.md`).
