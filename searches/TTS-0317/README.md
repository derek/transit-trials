# TTS-0317: a Sun-like star that fades deeply about every 109 days (Veil, TIC 165281735)

**Result:** Gaia DR4 728670102601913728 (TIC 165281735), an ordinary-looking Sun-like star, has faded by up to 99% of
its light on 94 of 310 nights watched by three surveys over 20.5 years (Catalina 2005-2016, Gaia 2014-2019, ZTF
2018-2025). The fades crowd into a window that comes back every **108.78 days** (95% range 108.51-109.00), and the
dimming is nearly the same in blue and red light. The star also glows in the infrared as if warm dust (about 500 K)
sits near it. Tier: **Unconfirmed signal** (case TTC-0046, Veil): the fading is real, what causes it is not settled.

> Draft, 10 Dec 2026. The search number TTS-0317 and case number TTC-0046 are provisional: they could not be reserved
> with `tools/tts_reserve.py` while GitHub work was paused. Re-check both against main before this folder is committed.

Star asked about by Derek (10 Dec 2026, "Let's explore DR4,728670102601913728"). Explored in one thread over five
passes the same day; every pass and correction is kept below. Model: claude-opus-5-5. Toolkit: DIPLO 0.20.1 from
PyPI (`pip install diplo`), used for the TESS light curve and a hunt; everything else is the scripts in `scripts/`.

## Data and where it came from
| What | File | Source used |
|---|---|---|
| Gaia DR4 catalogue rows (36 tables; a header-only file means no row) | `data/tbl_*.csv`, `data/dr3_row.csv` | ESA TAP gea.esac.esa.int (Heidelberg TAP gave HTTP 500) |
| Gaia DR4 per-pass brightness and positions | `data/dl_EPOCH_PHOTOMETRY.csv`, `data/dl_EPOCH_ASTROMETRY.csv` | ESA DataLink (DATA_STRUCTURE=DATAMODEL_STANDARD) |
| ZTF g and r light curves, 2018-2025 | `data/ztf_lightcurve.csv` | IRSA nph_light_curves |
| Catalina CSDR2, 646 points on 174 nights, 2005-2016 | `data/catalina_csdr2.csv` | nunuku.caltech.edu CSDR2 cone search (the old nesssi address is gone) |
| WISE / NEOWISE infrared | `data/allwise_mep.csv`, `data/neowise.csv` | IRSA TAP (allwise_p3as_mep, neowiser_p1bs_psd) |
| TESS sector 48 full-frame images | `data/tic165281735_lc_r2.csv`, `data/diplo_tess_s48_lc.csv` | MAST TESScut (no SPOC or QLP light curve exists) |
| Nights as magnitudes below normal | `data/combined_dimming.csv`, `data/all_nights_dimming.csv` | built by `scripts/combine.py`, `scripts/window_test.py` |
| Period and fade shape | `data/clock_shape.json` | `scripts/clock_shape.py` |
| Headline numbers | `numbers.json` | `scripts/headline_numbers.py` (recomputed from the raw files above) |
| ZTF main-sequence dipper table (Tzanidakis et al. 2025) | `data/tzanidakis2025_table2_mrt.txt`, `data/tzanidakis2025_81_dippers.csv` | IOP machine-readable table (article page blocked) |

The scripts were run from the project folder `/mnt/project-files/dr4-explore/728670102601913728/`; their path constant
`D` points there. Point it at `data/` to re-run them here. `scripts/astrometry_109d.py` imports
`ops/gaia-dr4/scripts/bh_gb5.py` from this repository read-only.

## What was found (numbers from numbers.json unless named)
- **The star.** G 14.75, about 5,350 K, about 777 parsecs away (parallax 1.29 mas), 58 degrees above the Milky Way's
  plane. Gaia RUWE 1.0 (DR3) / 1.05 (DR4): the positions fit a single star. No other Gaia source within 30 arcseconds.
  Gaia DR4 has no orbit, acceleration, compact-companion or planet row for it. DR4's 2.83-day "rotation" and its radial
  velocity scatter (±950 km/s) are not trustworthy for a star this faint and this variable.
- **Deep fades in three surveys.** Nights 0.3 magnitudes or more below normal: Catalina 55 of 174 (deepest 5.13 mag,
  99% of the light gone), Gaia 15 of 39 (2.21 mag), ZTF 24 of 97 (3.17 mag). Gaia and ZTF agree within a day in
  March-April 2019.
- **A rhythm.** A scan for a window that repeats, with its centre left free, peaks at 108.78 days (centre MJD 59998.2
  + N x P, ±22 days). Resampling whole cycles 150 times gives 95% range 108.51-109.00 days. 65 of 114 nights inside the
  window are dimmed (57%, 95% range 48-66%) against 29 of 196 outside (15%, 11-20%). That split uses the same nights the
  period was fitted on, so it shows the size of the effect rather than testing it. Stronger checks: (1) the period scan
  beats the 99th percentile of other periods (contrast 0.41 against 0.25, pass 3); (2) a window from a chart Derek
  uploaded (109.15 days, made elsewhere) applied unchanged to Catalina alone, 2005-2011, gives 50% against 21% (p =
  0.002); (3) the window centre fitted separately on 2005-2010, 2011-2016 and 2017-2025 lands 0.0, +0.5 and -1.5 days
  from the overall one, so the clock does not drift over 20 years.
- **Not clockwork.** Fades also happen outside the window (including two 9-10% dips in TESS sector 48, which fell
  outside it), and single fades come 2-3 weeks early or late. The average fade is roughly symmetric and lasts about 45
  days (asymmetry -0.04, 95% -0.18 to +0.08); at its middle 89% of nights are dimmed (95% 56-98%).
- **Nearly grey.** On 19 dimmed Gaia passes the blue channel loses only 1.16 times as much light as the red one, so
  dimming goes as wavelength to the power -0.36. Interstellar dust gives about -1.4. Big grains or clumps thick enough
  to block light of every colour do this.
- **Warm dust.** WISE sees the star brighter than a bare Sun-like star: about 32% more at 4.6 microns and about 7 times
  more at 12 microns. A rough one-temperature fit gives dust near 500 K holding about 2% of the star's light. WISE
  itself saw dips in November 2010, May 2016 and December 2016 (pass 2; `scripts/summary_plot.py`).
- **No heavy companion on the 109-day orbit.** Gaia DR4's 77 position measurements show no wobble at 109 days. Planted
  wobbles of 0.15 mas are recovered 187 of 200 times, so anything orbiting there is under about 0.3-0.45 solar masses
  (a faint red dwarf, a brown dwarf or a planet is allowed). The star's position does not shift while it is dimmed
  (-0.07 ± 0.11 and -0.01 ± 0.08 mas per 100% dimming), so no second light source is left over when it fades.
- **Not obviously young.** Gaia DR4 shows no hydrogen-alpha emission (equivalent width 0.12 ± 0.57 Å) and low
  activity; it is not on Gaia's young-star list. It moves 50-70 km/s relative to the stars around the Sun, fast for a
  young star.
- **TESS.** Only sector 48 (Jan-Feb 2022, full-frame images). DIPLO's hunt reports no repeating signal (correct: it is
  built for repeating transits). Its light curve and ours both show the two 9-10% dips.

## Known before?
ADS full-text search for seven names (10 Dec 2026, 15:35 UTC): 0 hits. Not in SIMBAD (Harvard copy; Strasbourg was
down) or VSX. Not among the 53 stars of Contardo & Hogg 2024, the ASAS-SN "big dippers" search (too faint), or the 81
stars in Tzanidakis et al. 2025 (nearest 14 degrees away). The scripted look-up (`tools/literature.py`, 17:48 UTC,
cases/TTC-0046/literature/) found four catalogues that list it as variable, none with an explanation: ATLAS (Heinze
et al. 2018, ATO J156.4449+27.0545, class irregular; automatic period 205.5 days, alternative 102.8 days, from about
two years of data), WISE (Petrosky et al. 2021: W1 swings 0.8 mag, skewed toward fades, not periodic; Chen et al. 2018
suspected variables) and Gaia DR2's large-amplitude variables (Mowlavi et al. 2021). CORRECTION: earlier messages said
ATLAS was its only appearance. Nothing found is never proof a find is new. Not measured: ASAS-SN Sky Patrol (connection refused from this machine) and
ATLAS forced photometry (needs an account).

## Corrections made along the way
- Pass 2 said "no period". That test (Rayleigh, Gaia and ZTF only) was too weak; pass 3 found the ~109-day window.
- Pass 3 said fades "deepen late and end abruptly". The pass 5 asymmetry test does not support it.
- The first TESS aperture was one pixel off the star; DIPLO's image registration showed it, and the re-centred curve
  agrees with DIPLO's.

## Forecasts (written before the data exist)
- First (pass 4, 10 Dec 2026 15:45 UTC, P 109.15 days): windows 22 Dec 2026 - 4 Feb 2027, then 11 Apr - 25 May 2027.
- Updated (pass 5, 10 Dec 2026 ~16:05 UTC, P 108.78 days, kept alongside the first): **16 Dec 2026 - 29 Jan 2027
  (middle 7 Jan 2027)**, then 4 Apr - 18 May 2027, 21 Jul - 3 Sep 2027, 7 Nov - 21 Dec 2027. Expect fades of 0.3
  magnitudes or more on roughly half the nights inside a window and under a fifth outside. Single fades wander by 2-3
  weeks.

## What would help
A spectrum (lithium and hydrogen-alpha) to tell a young star from an old one; nightly photometry through the
16 Dec 2026 - 29 Jan 2027 window (G 14.8, within reach of a 20-30 cm telescope with a camera); ZTF and ATLAS data as they
are released.

## Timing by era (added 10 Dec 2026)
Same nights and window as numbers.json, each night assigned to its nearest window centre. Nights faded inside / outside
the window: 2005-2009 18/28 against 8/41; 2010-2014 14/33 against 6/51; 2015-2019 27/39 against 7/51; 2020-2025 6/15
(95% range 20-64%) against 8/52 (8-28%). Fades more than a third of a cycle from the centre: 31 Dec 2005, 9 Nov 2007,
19 Nov 2009, 21 Mar 2010, 24 Mar 2012, 2 Jan 2015, 3 Nov 2015 (all 26-57% of light lost), then 8 and 11 Jan 2020 (94%
on the 11th, 51 days early) and 11-12 May 2020 (49%, 39 days early). After 2024: a fade on time (5 Jan 2024, 80%) and
one 29-30 days late (18-19 Sep 2024, 46%). Script: scripts/cycle_table.py.

## Spectra: Gaia pass-by-pass and SPHEREx (added 10 Dec 2026)
- Archive check at the star's position: no SDSS spectrum (SkyServer DR18), no DESI DR1 spectrum (NOIRLab TAP), none
  found in LAMOST (VizieR copies; the DR10 cone was not a clean check), too faint for Gaia's RVS.
- Gaia DR4 pass-by-pass BP/RP spectra: ESA bulk files, Golden_sample/XpEpochSpectrumGoldenSample, read with
  searches/TTS-0230/scripts/s01_gaia_bulk.py -> data/xp_epoch.parquet (80 passes). scripts/xp_look.py divides the 30
  dimmed passes (RP dimmed by 0.25 mag or more) by the median of 33 normal ones -> data/xp_look.json. The wavelength
  scale is a rough straight-line map of Gaia's pseudo-wavelength (BP's red edge is at low pseudo-wavelength; the BP and
  RP curves meet at 0.66 microns, 1.10 against 1.08, which supports the map).
- SPHEREx DR1: image list from IRSA TAP (spherex.obscore, position inside s_region) -> data/spherex_images.csv;
  scripts/spx_get.py downloads 0.035-degree cut-outs (about 1 GB, not kept here); scripts/spx_phot.py sums a 5x5-pixel
  box with a local sky ring, no aperture correction -> data/spherex_phot.csv (253 of 254 images; one at the cut-out
  edge). Light remaining = flux divided by the median of the nine nearest-wavelength images from November 2025 and
  April-May 2026. Run the scripts from a folder holding these files (paths are relative).
- Results: fade of 25 April 2025 (0.16-0.19 at 0.75-0.81 microns, 0.27 at 1.10, 0.47-0.57 at 2.45-2.65, 0.76 at 3.77),
  recovery by 7 May; dips of 15-18% on 17 and 19 November 2025; outside fades the spectrum runs above a 5,350 K
  blackbody tied at 1.3 microns by 11-22% beyond 3.7 microns (a blackbody is a crude stand-in for the star: it is also
  off by -11% at 0.8 and +14% at 1.7 microns).
