# Process notes: transit-timing (TTV) search, 26 Nov 2026

New or changed process steps from this run, for the transit-trial process guide.

## Steps that worked and should be kept

1. **Two-stage timing for big swings.** A box-dip scan over a wide window (±max(2 durations, 0.2 d),
   capped at 0.2 P) finds each transit first; the fine template fit then searches ±max(0.5 T14, 30 min)
   around that. A fixed window around the straight-line ephemeris lost TOI-216 c (it moves ±9.6 h), and the
   template fitted to a misaligned fold came out with zero depth.
2. **Noise baseline = the planet's own transit injected into its own light curve** at other orbital
   phases, timed with the identical code (coarse step, template refit, fine step, statistics). This
   carries the star's spots, flares, gaps and cadence changes. Three separate sets: calibration (6
   phases), held-out noise (4), injections (4). Held-out noise: 0 of 1,227 pass.
3. **Per-star error scaling** β = sqrt(max(1, median reduced χ² of the star's calibration fakes)), computed
   leaving the fake being scored out. Errors are never scaled down.
4. **Clock check across stars.** Fakes share the real time stamps, so they cannot see a clock error.
   Average the residuals of all no-signal planets per sector instead (max 0.49 min in sectors with ≥ 10
   planets).
5. **Re-found answers from other threads** (TOI-275 and TOI-827 eclipse-timing triples) are a free
   pipeline check across methods.
6. **Prior catalogues to cross-match for TTV claims:** Ivshina & Winn 2022 (382 hot Jupiters),
   Wang et al. 2024 (326 hot Jupiters), Naponiello 2025 (arXiv:2511.16504; 423 confirmed single-planet TESS
   systems; machine table in the arXiv source, `ttv_summary_table.tex`), Nabbie et al. 2026 (175 multi-TOI
   systems, sectors 1-69). Unconfirmed single-TOI candidates (PC/APC) are not covered by any of them.
7. **Gaia DR3 two-body orbits via the Heidelberg TAP** (`gaiadr3.nss_two_body_orbit`; VizieR and CDS
   SIMBAD were unreachable, SIMBAD's Harvard mirror worked). An SB1 orbit at the transit period is a cheap,
   decisive "this is a star" test (TOI-924).

## Mistakes caught, and the fix

1. **NaN injection.** The fake injector computed `amp * sin(2π t / period)` with period 0 for no-TTV fakes:
   `0 * sin(inf)` is NaN, which made the whole light curve NaN and silently dropped most fake transits.
   Fix: only add the wobble when the amplitude is non-zero. Lesson: check that fakes return as many
   transits as the real planet.
2. **Template not refitted on the fake.** The fake's template was fitted to the light curve *without* the
   injected transit (depth ≈ 0), so fake timings were junk and their scatter was 3-4× the real one. Fix:
   pass the injector to the template fit too. Same lesson: compare fake and real timing errors; they
   should be similar.
3. **One bad transit time dominated the first noise baseline** (Δχ² max 3,468 from a fake with one
   misfit time). An outlier rule (error > 5× median, or > 5 robust σ from a straight line, up to 3 passes)
   was added and applied to real and fake series alike, before any real result was looked at. The
   maximum fell to 430. A smooth wobble, even ±9.6 h, is not clipped (its residual MAD is of order its
   amplitude).
4. **Sibling planets with TTVs leak into fakes** when masked by their straight-line ephemeris
   (TOI-216 b). Other TOIs on the star are now masked ±(duration + 3 h).
5. **Numerical conditioning.** Fitting a sinusoid to raw times (~2,000 d) via normal equations is badly
   conditioned; fit residuals of the straight line, with epoch centred and scaled.
6. **Two wrong citations** typed from memory into the verdicts table (Kipping 2019 for TOI-216, Bonomo
   2025 for TOI-282). Caught by checking each with ADS; rows superseded with `vd.supersede()` and rewritten.
   Lesson: look up every citation before writing it anywhere.
7. **Sector label 1751** appears in the cache for a few stars (camera 4, BTJD 4055-4062). Harmless for
   timing; worth a look in `lccache`.

## Speed

Vectorising the fine-timing grid (projection of the quadratic baseline out of the data and of all trial
models at once), the coarse box scan and the sinusoid period scan made the run 3× faster: 346 planets ×
15 timing series each ran in about 40 minutes on 4 cores.

## Gates (frozen: `calibration/ttv_gates_v1.yaml`, tests: `tests/test_ttv_gates_go_red.py`)

| Gate | What | Cutoff |
|---|---|---|
| T0_data | ≥ 8 timed transits, ≥ 3 noise-baseline fakes | |
| T1_null | calibrated Δχ² of wobble or curve vs straight line | > 430.2 (wobble) or > 119.4 (curve) = maxima of 1,634 fakes |
| T2_own | wobble (or curve) size vs the largest fitted to the star's own fakes | > 5× |
| T3_spot | |correlation of timing shift with transit depth| | < 0.5 |
| T4_loso | drop each sector in turn; Δχ² stays above the smaller cutoff | > 119.4 |

All gates fail closed (empty, NaN or non-numeric → unmeasured). Each is made to fail once in the tests.

## Limits to fix next time

* The drop-one-sector gate removed a published TTV system (TOI-270). Consider dropping whole seasons
  and requiring the signal in ≥ 2 seasons instead.
* Completeness is ~61% at 8× the timing error; a fixed-shape trapezoid and a single wobble period are
  simple choices. A photodynamical or two-planet model would do better for real systems.
* No pixel-level test was run on the two leads (the neighbour-brightness argument was used instead).
