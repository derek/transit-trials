# Transit-timing search for hidden planets (26 Nov 2026)

## In plain words

When a planet passes in front of its star, it should do so like clockwork. If another, unseen planet is
tugging on it, the transits arrive a little early or late in a slow, repeating pattern. Astronomers call
this transit-timing variation (TTV). We timed every transit of 346 known TESS planets and planet
candidates, each watched by TESS for years, to look for that pattern.

**Result: no new hidden planet.** Nine timing signals stood out above the noise. Seven are already
published (four planet systems known to have timing changes, one planet whose timing change was reported
in a 2025 survey, and two eclipsing star pairs with known third stars). The other two, **TOI-924** and
**TOI-1425**, are not planets at all: both are pairs of stars eclipsing each other, and their eclipse
times drift in a way that points to a **third star** in each system. Neither drift has been published.
Because TESS has not yet watched a full cycle, we can only say the timing curves; we cannot measure the
third star's orbit. Both are recorded as **leads**, not findings.

## What was searched

| | |
|---|---|
| Sample | 346 TOIs (planets and candidates) on 338 stars, from the ExoFOP TOI list fetched 2026-11-26 02:34 UTC |
| Cuts | not a false positive; period > 0.5 d; ≥ 6 TESS sectors spanning ≥ 20 sectors; ≥ 10 expected transits; expected single-transit S/N > 8 |
| Data | SPOC 2-min where available, else TESS-SPOC full-frame (10/30/200 s cadences handled); 35 faint TOIs had only MIT QLP light curves |
| Measured | 318 planets (28 unmeasured: too few usable transits, no light curve, or too few fakes) |

## How the timing was measured

1. **Coarse step:** a box-shaped dip is searched over a wide window around each expected transit, so even
   very large timing swings (TOI-216 c moves ±6 hours) are followed.
2. **Template:** the transits are lined up and fitted with one fixed shape (a trapezoid, exposure-time
   integrated).
3. **Fine step:** each transit's mid-time is fitted with that shape plus a gently curved local baseline.
   Error bars come from how fast the fit gets worse away from the best time.
4. **Statistics:** a straight-line schedule (constant period) is compared with a schedule plus a
   repeating wobble (any period from 2 orbits to twice the data span) and with a slowly speeding-up or
   slowing-down schedule (a curve). The improvement in fit is the signal strength (Δχ²).
5. **Outliers:** the same rule for real and fake planets: drop a transit whose error is 5× the median,
   then any single time > 5 robust σ from the straight line (a smooth wobble, even ±6 hours, is not
   touched by this).

## How we know what "noise" looks like

The planet's own transit shape was copied into its own light curve at other points in the orbit, where
no transit happens (14 fake planets per star), and timed with exactly the same code. These fakes share
the star's real noise: starspots, flares, gaps, the change from 30-minute to 2-minute data.

* **Noise baseline (6 fakes per star, 1,634 in all):** sets each star's error scaling and the cutoffs:
  Δχ² > 430.2 for a wobble and > 119.4 for a curve. These are the maxima over all 1,634 fakes (the 99th
  percentiles are 33.0 and 8.6). Frozen in `calibration/ttv_gates_v1.yaml`.
* **Held-out noise (4 more fakes per star, never used for the cutoffs):** **0 of 1,227** pass.
* **Injected wobbles (4 fakes per star with a fake TTV of 2, 4, 8 or 16× the star's timing error):**
  recovered 1%, 23%, 61% and 75%; when found, the wobble's period came back within 20% in 96-100% of cases.

Further gates for anything above the cutoff: the wobble must be > 5× the largest wobble fitted to the
star's own fakes; timing shifts must not track transit depth (|r| < 0.5; a starspot crossed during transit
moves both); and the signal must survive dropping any one TESS sector.

**Clock check.** The fakes use the real time stamps, so they cannot reveal a spacecraft-clock error.
Instead we averaged the timing residuals of all planets without a signal, sector by sector: in the 93
sectors with ≥ 10 planets, no sector is offset by more than 0.49 minutes (largest 3.6σ), far below the
5-80 minute signals below.

## Results

| TOI | What it is | Timing signal | Verdict |
|---|---|---|---|
| 216.01 | TOI-216 c, planet in 2:1 resonance with TOI-216 b | ±9.6 h, period 1,482 d | known (Dawson et al. 2019; Nesvorný et al. 2022) |
| 2202.01 | TOI-2202 b, warm Jupiter with a resonant companion | ±81 min | known (Trifonov et al. 2021) |
| 282.01 | HD 28109 c, three-planet system | ±5.7 h curve | known (Dransfield et al. 2022; Barone et al. 2025) |
| 1408.01 | TOI-1408 b, hot Jupiter with an inner companion | ±7 min, 138 d | known (Korth et al. 2024) |
| 1859.01 | TOI-1859 b, eccentric warm Jupiter | ±11 min, ~2,500 d | known: Naponiello 2025 reported P ~2,700 d, ±9 min |
| 275.01 | eclipsing star pair (TFOP: likely EB) | ±6.7 min | known third star (Czavalinga et al. 2023); also found by this project's eclipse-timing search |
| 827.01 | eclipsing star pair | ±12 min | known third star (Czavalinga et al. 2023); also found by the eclipse-timing search |
| **924.01** | **eclipsing star pair**, Gaia DR3 spectroscopic orbit at the same period (12.122 d, 24 km/s) | ±9 min curve over 2020-2025 | **lead: probable third star** |
| **1425.01** | **eclipsing star pair** (BD+68 1260), Gaia RUWE 19 | ±5 min over 2019-2025; odd and even eclipses move together | **lead: probable third star** |

Near misses: TOI-270 (published TTVs, Kaye et al. 2022) passed the noise cutoff but failed the
drop-one-sector test, because its signal rests on a few sectors; TOI-4432.01 failed the starspot test
(r = −0.52).

**Agreement with the largest earlier survey** (Naponiello 2025, 423 confirmed single-planet systems):
50 planets overlap. Of their 46 "no TTV", we flag none. Of their 3 "significant", we flag 2 (TOI-1859,
TOI-2202) and miss TOI-1611 (6.5-min wobble, below our cutoff). Of their 1 "weak", we miss it. Our cutoff
is deliberately stricter.

### TOI-924 and TOI-1425 in more detail

* **Not planets.** TOI-924: Gaia DR3 found the star moving at 24 km/s with a 12.122-day period, matching
  the dips (12.127 d), so the companion is a star (at least about 0.29 solar masses). A 2023 study using
  Gaia orbits already classed TOI-924 as an eclipsing binary (arXiv:2310.12380, its table of TOIs). TOI-1425: catalogued as an
  eclipsing binary (2026 flare study), TFOP calls it ambiguous with significant odd/even differences.
* **On target.** For both, the nearest Gaia neighbours (within 60") are 7.7 (TOI-1425) and 9 (TOI-924)
  magnitudes fainter: even a total eclipse of any of them is too small to make the observed dips. A
  pixel-level test was not done.
* **Both eclipses move together (TOI-1425).** Odd and even eclipses shift by the same amount season by
  season (e.g. −5.1 and −3.1 min in one season, +2.8 and +4.5 in another), which is what a third star
  does by moving the whole pair back and forth (light takes longer to reach us from the far side).
* **Size of the third star (rough).** If the wobble is light-travel time, the pair moves about 1.1 AU
  (TOI-924) and 0.6 AU (TOI-1425) along our line of sight, which needs a third star of at least about 0.4
  and 0.3 solar masses. These numbers come from one possible orbit only.
* **Why only "leads".** When we injected the same wobble into each star's own fake transits, its period
  came back in only 1 of 4 tries for each star. The data show a real curve, but not its period or size.
  For TOI-1425, the Gaia astrometric noise (RUWE 19) and its radial-velocity scatter (9.4 km/s robust
  amplitude) are independent signs of an extra body, but Gaia DR3 gives no orbit for it.
* **Novelty:** no timing study of either found in ADS full text (26 Nov 2026), and neither is in the four
  TESS timing catalogues checked (Ivshina & Winn 2022; Wang et al. 2024; Naponiello 2025; Nabbie et al.
  2026, which covers only multi-TOI systems).

## Completeness and limits

* About 61% of wobbles 8× the timing error (median 18 minutes) are found; small wobbles (2× the error,
  about 5 minutes) almost never. Many published TTVs are smaller than that.
* Planets need strong individual transits (selection S/N > 8), so small planets were not tested.
* The drop-one-sector test can remove real signals that rest on few sectors (TOI-270).
* QLP-only stars (35) were scored with the same cutoffs; their own noise maximum (254.5) is below the
  cutoff, so the cutoffs hold for them.

## Files

`scripts/` (ttvlib.py timing, run_ttv.py run, analyze.py scoring, ttvgates.py gates, clock_check.py,
ltte_check.py, ads_check.py, plot_oc.py), `data/` (targets, scores, calibration, injections, clock check,
novelty notes), `figures/oc_TOI*.png`. Raw per-planet timing files: `data/results_json.tar.gz`
(project folder only; regenerate with `run_ttv.py 4` then `analyze.py score`).

AI assistance: the search, analysis and this report were produced by Claude (model `claude-opus-5-5`).
