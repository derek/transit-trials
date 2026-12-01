# TTS-0114: independent re-test of TIC 358943696.01, an Exoplanet Watch campaign candidate (ruled out as a planet)

**In plain words:** an Exoplanet Watch observing-campaign flyer (October 2026) asked volunteers to observe "a new
exoplanet candidate", TIC 358943696.01: a 14.38 ppt dip lasting about 8 h 51 min every 13.5627337 days. We re-tested it
with our toolkit. **The dip is real and on the target star, but it is ruled out as a planet:** the object would be about
18 to 21 Earth radii (1.6 to 1.9 Jupiters), and the dip lasts too long for this star on a circular orbit. TRICERATOPS
gives FPP 0.72 (mean of 20 runs) with an eclipsing pair of stars the most likely cause. Case page: [TTC-0036 (Outsize)](../../cases/TTC-0036/).

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for the project lead. Verdict rows: sample `TTS-0114_exoplanet-watch`
in the shared verdicts table (run `2026-12-01_TTS-0114_exoplanet-watch_93ec61`). Identical earlier writes under the
numbers TTS-0112 and TTS-0113 (each taken meanwhile by another search) are marked superseded with `vd.supersede()`.

## What was run

| | |
|---|---|
| Star | TIC 358943696 (Gaia DR3 2881330629303795328, V 13.25), not a TOI, CTOI, SPOC TCE or TESS-SPOC full-frame detection (lists fetched 30 Nov-1 Dec 2026, see `diplo-qlp/REPORT.md`) |
| Data | MIT QLP full-frame light curves, Sectors 17 (30 min), 57 and 84 (200 s), through the shared cache (`lccache` source `qlp`). MAST has no SPOC or TESS-SPOC light curve for this star, so DIPLO 0.1.0 on its own says "no light curve" (not measured) |
| Loader | `scripts/qlp_load.py` hands DIPLO the QLP raw aperture flux (`sap_flux`) under the names it reads; DIPLO's own detrending, gates and tests are unchanged. The `source` text inside `diplo-qlp/results.json` is DIPLO's fixed label, not what was read |
| Step 1 | `scripts/run_qlp.py`: DIPLO 0.1.0 single-star run with `--period 13.5627337` (search, same search upside down for this star's cutoff, cheap gates `periodic_gates_v7`). Output `diplo-qlp/` |
| Step 2 | `scripts/deep_qlp.py`: the run stops at cheap gate G3 (size under 8 Earth radii, built for small-planet hunts), so, as for Goliath (TTS-0041), the unchanged deep tests were run anyway: `pipeline.deep_periodic`, `deep_tests_v8`, TRICERATOPS always on (20 runs). Output `data/deep_qlp.json`, step log `data/deep_qlp.log` |
| Step 3 | `scripts/record.py`: verdicts rows |

## Results

| Test | Result |
| --- | --- |
| Search score | 20.5, above this star's upside-down cutoff 14.86 |
| Odd / even, secondary | pass (0.6 sigma apart; secondary −411 ± 271 ppm) |
| Size (cheap gate G3) | **fail**: 20.1 Earth radii from depth and TIC radius (cutoff under 8) |
| Star density | **fail**: fit 0.14 (0.08-0.19 at 3 sigma) vs measured 0.40 solar; an eccentricity of at least 0.35 would be needed |
| Shape | pass: flat-bottomed, impact parameter 0.45 ± 0.18, radius ratio 0.118 ± 0.003, T14 8.68 h |
| Pixels | pass: target is the best host; aperture growth 0.50 vs 0.52 planted on target, 0.33 one pixel away |
| LEO-Vetter | pass (no flags) |
| Held-out dips | pass (recorded only) |
| Gaia / LAMOST | RUWE 0.94, nothing flagged; Gaia FLAME radius 1.62 vs our 1.39 solar radii (flagged, 3.7 sigma) |
| TRICERATOPS | FPP 0.724 mean of 20 runs (range 0.317-0.982), NFPP 0; top scenarios EB 0.62, PEB 0.35, TP 0.03. Assumes the dip is real and a typical target |

Overall: ruled out (density test, `pipeline.overall`), backed by the size.

## Network notes (1 Dec 2026)

The ESA Gaia archive was offline for DR4 preparations and SIMBAD (Harvard and Strasbourg) and VizieR were down. The Gaia
steps above were answered from the shared cache; the literature look-up (`cases/TTC-0036/literature/`) is "unmeasured" for
SIMBAD and VizieR. ADS found 0 papers.

## Suggested test improvements

- DIPLO 0.1.0 reads SPOC light curves only; QLP-only stars (common among campaign and amateur candidates) need a loader like
  `scripts/qlp_load.py`. QLP support is already on the DIPLO roadmap (0.6), so nothing new to queue.

## Drawing on the case page

The case page's drawing shows the likeliest picture, a small star: its 0.17 solar masses is a typical value for a star of
the companion's implied size (radius ratio 0.118 times our 1.39 solar radii, about 0.16 solar radii), not a measurement.
