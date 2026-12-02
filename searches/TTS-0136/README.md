# TTS-0136: TOI-2670.01 (TIC 190721237) re-tested before Gaia DR4 (Unconfirmed signal)

**In plain words:** TOI-2670.01 is a NASA planet candidate from May 2021: a giant-planet-sized dip every 12.93 days on
a bright Sun-like star that Gaia DR3 says wobbles far more than a single star should (RUWE 15). We re-tested it with
our toolkit ahead of Gaia DR4. **The dip is real, and archival speed measurements rule out a star orbiting the bright
star, but a near-twin star only 0.19 arcseconds away could host the dip instead, and three of our standard tests
could not run because the TESS catalogue gives the star no mass.** It stays an Unconfirmed signal. Case page:
[TTC-0037 (Sidecar)](../../cases/TTC-0037/).

Run 2 December 2026 (UTC) by Claude (model `claude-opus-5-5`) for the project lead, one of five well-studied NASA
candidates taken through the full case process before Gaia DR4. Verdict rows: sample `TTS-0136_toi-2670` in the
shared verdicts table.

## What was run

| | |
|---|---|
| Star | TIC 190721237 = TOI-2670 = TYC 7150-787-1 = Gaia DR3 5622175382330504320, T 9.6, 166 pc |
| Step 1 | `diplo TIC190721237 --period 12.928 --config full` (DIPLO 0.2.0, the pinned version; config `full@1`: search, same search upside down, cheap gates `periodic_gates_v7`). Output `diplo/` (report, results, provenance, run log). Light curves: SPOC/TESS-SPOC Sectors 35 and 62 (3 dips); Sectors 8, 89, 109 and 110 have no SPOC light curve |
| Step 2 | `scripts/deep.py`: the run stops at the cheap size gate (under 8 Earth radii, built for small-planet hunts), so, as for Goliath (TTS-0041) and Outsize (TTS-0114), the unchanged deep tests were run anyway: `pipeline.deep_periodic`, `deep_tests_v8`, TRICERATOPS always on (20 runs). First attempt `data/deep_attempt1.*`: TRICERATOPS hit an archive outage ("connection reset"). Second attempt `data/deep.json`, `data/deep.log` is the result used |
| Step 3 | `scripts/deep_mass.py` (**supplementary, information only**): the same deep tests with a star mass of 1.12 solar masses filled in from the CHIRON spectrum (log g 4.2) and the TIC radius. Only the density test changed (it passed); LEO-Vetter and TRICERATOPS still lacked input. Output `data/deep_mass_supplementary.*`. Never used for the tier |
| Step 4 | `scripts/ffi_timing.py`: each dip timed in TESScut full-frame images of every sector (information only). Output `data/timing/ffi_timing.json` |
| Step 5 | `scripts/harps_rv.py`: the 8 archival HARPS speeds (HARPS-RVBank, VizieR J/A+A/683/A125) fitted at the transit period. Output `data/harps/` |
| Step 6 | ExoFOP record (trimmed: observer names removed) `data/exofop_190721237.json`; Gaia DR3 row via `lc.gaia_for_tic` `data/gaia_dr3_row.json`; literature look-up in `cases/TTC-0037/literature/` |
| Step 7 | `scripts/record.py`: verdicts rows |

## Results

| Test | Result |
| --- | --- |
| Search score | 21.8, above this star's upside-down cutoff 14.86 |
| Odd / even, secondary | pass (3,980 ± 130 vs 4,040 ± 90 ppm; secondary −19 ± 66 ppm) |
| Size (cheap gate G3) | outside: 9.6 Earth radii from depth and TIC radius (cutoff under 8); a giant-planet size, not a failure of the planet reading |
| Shape | pass: flat-bottomed (large body Δχ² 16.7, V shape Δχ² 133), radius ratio 0.061 ± 0.002, b 0.42 ± 0.29, T14 3.54 h |
| Star density | **not measured** (TIC 8.2 has no mass for this star). Fit alone 1.66 ± 0.61 solar. Supplementary run with mass 1.12: pass (fit 1.19, star 0.78; repeat fits differ, so the fitted density moves by about 0.5) |
| Pixels | pass: target is the best host, next star Δχ² 333; 5 catalogued neighbours all excluded. TESS cannot see the 0.19" companion |
| Aperture growth | recorded only: 0.53 of the light inside 1 px (planted on target 0.48, one pixel away 0.33) |
| LEO-Vetter | **not measured** (star parameters missing) |
| Held-out dips | not measured (3 dips; 4 needed) |
| Gaia DR3 | RUWE 15.0, ipd_frac_multi_peak 62, harmonic amplitude 0.19 (all flagged, information only); no orbit, acceleration or eclipse; RV epoch scatter 3.08 km/s (cut 8.42, not flagged), but rv_amplitude_robust 9.9 km/s from 14 visits with p-value 0 |
| TRICERATOPS | **not measured**: FPP 0.80, NFPP 0 in all 20 runs (sd 1e-16), every scenario at exactly 1/15. That is a uniform answer, not a score; most likely because the TIC has no mass (the supplementary run did not change it, since TRICERATOPS reads the TIC itself). With every neighbour in: 0.857 / 0.29, the same kind of uniform answer |
| NASA full-frame report | none for this star (MAST, 2 Dec 2026); the 2-minute SPOC TCE exists |
| Timing (FFI) | 6 dips in Sectors 8, 35, 62, 89 within −7 to +20 min of the DIPLO schedule (P 12.926710, T0 2257.37438 BTJD); Sectors 109-110: scattered light or a gap (not measured) |
| HARPS speeds | 8 points, peak to peak 61 m/s, median error 2.1 m/s. A 0.08 solar-mass star on this orbit: K 5.7-6.5 km/s. Orbit at the dip's timing: K 8.0 ± 5.0 m/s with 10 m/s jitter, so at most about 0.30-0.33 Jupiter masses (3 sigma) if the dip is on the bright star. The fit needs about 20 m/s of extra noise (χ² 459 for 5 degrees of freedom without it) |
| Companion | 9 speckle measurements, SOAR 2021 and Gemini/Zorro 2024-2026: 0.186-0.1995", PA 100.8-102.2°, Δmag 1.18-1.39 at 562-879 nm; about 31 au projected, an orbit of roughly a century or more |

Overall (`pipeline.overall`): not measured (density, LEO-Vetter). Case tier: **Unconfirmed signal** (`lead`).

## What Gaia DR4 would need to show

Plain version: Gaia's big RUWE is most likely the close companion, not the dip. The useful DR4 item is the list of
dated speed measurements. Gaia DR3 already says those speeds vary by about 10 km/s, but HARPS says the bright star
is steady to 61 m/s, so something in the companion's light probably moves. If DR4's speeds repeat every 12.93 days
(or 25.85), the dip is a pair of stars in the companion's light and the case is ruled out. If they vary on some
other timescale, or not at all, the planet reading survives. An orbit in Gaia's position measurements at 12.93 days
would also count against it; a planet is far too light for Gaia to see that way (at most 8 micro-arcseconds).
Gaia's own brightness snapshots won't help: each one is good to only about 4% here (blended with the companion),
against a 0.4% dip. Details and numbers: `cases/TTC-0037/predictions/gaia_dr4.json` and the case's predictions P1-P2.

## Suggested test improvements

- **TRICERATOPS can return a uniform answer and DIPLO reports it as a score.** Evidence: this run, 20 of 20
  TRICERATOPS runs gave FPP exactly 0.80 (every scenario 1/15) on a star whose TIC has no mass. Obvious fix: mark a
  TRICERATOPS result `not measured` when its run-to-run spread is zero and the scenario probabilities are equal (cost:
  none expected, as a real score always varies between runs). Sureness: clear that the output is degenerate; likely
  (not proven) that the missing mass is the cause. One run so far, so by the runbook this is reported, not fixed.
- **Stars without a TIC mass lose three tests** (density, LEO-Vetter, TRICERATOPS). A mass from the spectrum or from
  Gaia, with its source recorded, would let them run. Seen once here; worth counting in later runs. Hunch-level on how
  common it is.

## Network notes (2 Dec 2026)

The first TRICERATOPS attempt failed on an archive outage; the retry 5 minutes later ran. The VizieR CDS mirror
returned 404s for direct table queries, so the Harvard mirror (used by `tools/literature.py`) was used.

## Drawing on the case page

The page's default drawing shows a planet-sized body against the bright star, labelled "if it is there". It does
not draw the 0.19" companion.
