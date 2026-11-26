# Process notes: paper run on TIC 38699429.01 (new or changed steps)

Written 2026-11-26 for the transit-trial guide. Each step below was added in this run, prompted by
a published amateur Research Note (Rabtsevich 2026, Zenodo 10.5281/zenodo.22967456) and by advice
from working exoplanet researchers on Reddit that Derek passed along. For each step: what to do, the
threshold or output, roughly what it costs, and what it gave for TIC 38699429.01.
Scripts are in `scripts/`, outputs in `data/`.

## Where these steps sit in the pipeline
They belong to the expensive battery that only runs on candidates that already passed gates G0-G7
(see `../candidate2/PROCESS_NOTES.md`). Two of them are also cheap enough to become gates:
LEO-Vetter (new gate G1b) and the CDPP S/N check (new bookkeeping step after G0b).

## New steps

| # | Step | How | Pass/fail rule | Cost | Script |
|---|---|---|---|---|---|
| P1 | **LEO-Vetter** automated flux-level vetting (Kunimoto et al. 2025) | `pip install leo-vetter`; feed time, detrended flux, error, P, T0, duration and stellar params into `TCELightCurve.compute_flux_metrics`, then `check_thresholds(...,'FA')` and `'FP'` | must pass all FA and FP tests, on all data **and** on the held-out sectors alone | ~1 min | `leo.py` |
| P2 | **Why didn't NASA find it?** SPOC-style S/N per sector | read `CDPP2_0` from each TESS-SPOC light-curve header; scale to the transit duration as CDPP_T14 = CDPP2h × sqrt(2 h / T14); MES ≈ depth × sqrt(N_transits) / CDPP_T14; compare with SPOC's 7.1 | bookkeeping, not a gate: explains a missing TCE. If MES > 7.1 in many sectors and there's still no TCE, look harder at why (crowding, flags, wrong aperture) | ~2 min (download headers) | `cdpp.py` |
| P3 | **Own stellar parameters** instead of the TIC | 2MASS Ks + Gaia parallax → M_Ks; radius from Mann et al. (2015), mass from Mann et al. (2019), Monte Carlo; Teff from the Pecaut & Mamajek table in BP-RP and in M_Ks as a cross-check | gives the independent density for P4 | seconds | `stellar.py` |
| P4 | **Free-density transit fit** | exposure-integrated batman + emcee; free T0, P, k, b, log density, limb darkening, a jitter term per cadence; **no density prior** | (a) transit-derived density must agree with P3 within 3σ; (b) grazing fraction (b > 1−k) should be small. A grazing solution or a density mismatch is a red flag | ~10-20 min | `tfit.py` |
| P5 | **Gaia binarity metrics vs. peers** | query Gaia DR3 for ~5,000 stars with the same G, colour and distance range; compare RUWE, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, astrometric_excess_noise_sig and the corrected BP/RP excess C* (Riello et al. 2021) | flag any metric above the peers' 97.7th percentile | ~5 min (Heidelberg TAP can be slow: query with TOP and simple WHERE) | `gaiapeers.py` |
| P6 | **Companion-host test** (planet around an unseen bound companion) | for companion masses 0.075 Msun up to the target's mass: take radius, density and RP-band flux ratio from the Pecaut & Mamajek table, refit the light curve with density fixed to the companion's and the depth diluted by the primary; Δχ² vs. the target-host fit | report the mass range excluded (Δχ² > 25) and disfavoured (Δχ² > 9) | ~5 min | `comphost.py` |
| P7 | **Faintest blended source allowed** | combine the centroid offset limit, the maximum eclipse depth allowed by the shape test (k < 0.3 → true depth ≤ ~9%) and the observed depth: a blended source must supply ≥ observed depth / max depth of the light | state the Δmag limit; list every catalogued star (Gaia, VHS) inside that limit and 2 TESS pixels, and which test kills each | minutes, uses earlier outputs | in paper Sect. 4 |
| P8 | **Odd/even power at FFI cadence** | measure odd/even depths separately for 30-min-only data; inject an EB at 2P with chosen odd/even ratio and check it is recovered | report the smallest odd/even difference detectable at 3σ with the 30-min data alone | ~5 min | `inject.py` |
| P9 | **Make every check fail once** | divide out the best-fit transit, then inject: nothing (empty), EB at 2P with unequal depths, a secondary eclipse, a V-shaped eclipse, a too-large eclipse; run LEO-Vetter and our own odd/even on each | every injected false positive must be flagged by at least one test; the empty case must fail as a false alarm (guards that pass on empty input are bugs) | ~15 min | `inject.py` |
| P10 | **Rebuild the search null** | run the unchanged search code on inverted light curves (2 − flux) of random sample stars; top SDE per star = noise-only draw; extrapolate the maximum to the full sample size with a Gumbel fit | the detection threshold must sit above the null's expected maximum for the whole survey, or later gates must be shown to remove the excess | ~1 h for 80 stars on 2 cores | `nullfetch.py`, `nullsearch.py` |
| P11 | **"Would a background EB also pass?"** column | for every test in the paper's table, write down whether a blended eclipsing binary would also pass it | tests that a background EB would also pass don't count as evidence against blends | writing only | paper Table 1 |
| P12 | **Archival spectra** | check LAMOST (only northern sky, Dec > about −10°), ESO archive (TAP ObsCore cone), RAVE, GALAH, Gaia RVS / XP flags | note what exists; a spectrum can confirm spectral type and catch a double-lined binary | ~5 min | in paper Sect. 1 |
| P13 | **Re-derive headline numbers from raw output** | every number in the paper is recomputed in this run from raw files (`data/*.json`, chains), or read directly from an earlier run's raw output file, never copied from a summary or report | list the source file for each number | — | `numbers.md` |

## Findings that should change the guide
- **The SDE > 9 search threshold is not a false-alarm control on its own (P10 result).** On 80 random
  sample stars, the unchanged search run on inverted light curves gave top SDE > 9 for 24 of 80 (9 of
  the 65 quiet stars). A Gumbel fit to the quiet stars predicts a noise maximum of about 17 over the
  4,028-star survey, about 850 noise-only stars above 9, and SDE about 26 for a 0.1% survey-wide false
  alarm. Variable stars reach SDE 443 on inverted data. The later gates (at least 2 strong seasons,
  contrast, vetting, pixels) are what actually remove false alarms. **Change for the guide:** set the
  first-pass SDE threshold to about 26 (or re-derive it from the null for each new sample), and keep the
  season and shape gates for variable stars. Files: `data/null_search*.jsonl`, `data/null_stats.json`.
- **LEO-Vetter is not enough on its own (P9 result).** It caught an empty light curve, an EB at 2P with
  unequal depths, and a secondary eclipse. It passed a V-shaped eclipse and a large eclipse diluted to
  the same depth; only our free-dilution shape test (`shapetest.py`) caught those. Keep both.
- **Odd/even has little power at 30-min cadence (P8 result).** A 30% odd/even difference was found at
  4.9σ with all 94 transits but only 2.5σ with the 30-min sectors alone. Report the limit, not just "passed".
- **Red noise matters for Δχ² arguments.** The binned residuals give β up to 1.44 (200-s data), so divide
  Δχ² by about 2 before quoting a sigma (`rednoise.py`).
- **TESS-SPOC header CDPP is the quickest way to explain a missing TCE** (P2).
- **LAMOST cannot observe southern-CVZ stars.** For Dec < −10° skip it and use the ESO archive.
- **VHS (VISTA) near-IR catalogue** is a free extra companion/blend check at 1-12″, deeper than 2MASS;
  reachable via the VizieR CfA mirror (II/367/vhs_dr5).
- **TeX for papers:** `apt-get install texlive-latex-extra texlive-publishers` gives `aastex631.cls`
  in the sandbox.
