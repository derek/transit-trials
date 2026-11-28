# A new planet candidate in TESS data: TIC 38699429

Written 25 Nov 2026. Copied from the original project report (a Claude Doc). Only formatting changed.

## Bottom line

Public TESS data show a strong **planet candidate** that is on no candidate list around the small red dwarf **TIC 38699429** (2MASS J04244516-6200307, Gaia DR3 4676612253064169344). It lies about 57 parsecs (190 light-years) away, in the southern sky in the constellation Reticulum.

- Every **11.71818 days** the star dims by about **2.4%** for about **1.1 hours**.
- If it is a planet, it is about **2.8 Earth radii** wide, a "sub-Neptune", orbiting a star about a sixth the Sun's size.
- It would get about **70% of the sunlight Earth gets**. That puts it inside the star's habitable zone, with an equilibrium temperature of roughly 250 K (about -20 °C, before any greenhouse warming).
- It is not a TOI, not a CTOI and not in the NASA Exoplanet Archive. I found no papers about the star.
- **Correction, 27 Nov 2026:** this report first said NASA's pipeline never flagged the signal. That was wrong. NASA's search of the full-frame images (TESS-SPOC, Sectors 56-69, report dated September 2024) did detect the same signal: period 11.71829 days, detection strength (MES) 11.9, 16 transits, not marked as an eclipsing binary. We had checked only NASA's list for 2-minute targets. The detection is therefore not new; what is new here is the vetting. It was never made a TOI. Values: `reviews/data/tic38699429_tess_spoc_ffi_dv.json`.

**What is claimed:** a well-vetted transiting *planet candidate*. It passed every test I could run with public data, listed below.

**What is not claimed:** a confirmed planet. Confirmation needs a measurement of the planet's mass, normally from radial velocity (the star's wobble), or high-resolution imaging to rule out an unresolved companion star. The star is faint (V about 19), so that will take a large telescope with an infrared spectrograph.

The same search also kept two weak, possibly Earth-sized signals and rejected three others. Details are further down.

## How the search worked

**Where I looked.** TESS keeps returning to two patches of sky around the poles of the ecliptic. Stars there get 20 to 39 sectors of data (each sector is about 27 days), spread over 2018 to 2024. I took every star there that has the TESS-SPOC full-frame light curves (MAST high-level science product) and that the TESS Input Catalog lists as a red dwarf (cooler than 3,900 K, smaller than 0.6 solar radii). That gave **4,028 stars** and about 129,000 light-curve files.

**Why red dwarfs.** A planet blocks a fraction of the star equal to (planet size / star size)². Around a star a fifth the Sun's size, an Earth-sized planet blocks 25 times more light than around the Sun. Most of these stars are fainter than the official searches prioritise.

**The search.** For each star I:

1. kept only good-quality points and averaged them into 15-minute bins;
2. removed slow brightness changes (spots, instrument drifts) with a running median about 12 hours wide;
3. folded the data at about 100,000 trial periods from 0.5 to 40 days, at transit durations that suit a red dwarf, and recorded how much better a box-shaped dip fits than a flat line;
4. added that score across the 3–5 observing seasons, so a real signal builds up while flukes from one season do not.

I then removed signals already listed in ExoFOP (TOIs and CTOIs) or the NASA Exoplanet Archive, as of 25 Nov 2026.

**Sanity check.** The sample contains 58 known planets or planet candidates with periods of 0.5–40 days, with depths as small as 130 parts per million. The search found **52 of the 58 (90%)**, including all three planets of TOI-789.

**Automatic cuts.** Of 607 signals that stood out, 6 survived automatic screens. Those screens rejected anything that looks like starspots (rotation at the same period), unequal alternating dips, a dip at half-phase, structure outside the dip, a signal carried by one or two events, or a signal missing from a season. All 6 survivors then went through the hand checks below.

## The candidate in numbers

| Quantity | Value | Source |
| --- | --- | --- |
| Star | TIC 38699429, M5 dwarf, TESS mag 15.27, Gaia G 16.80 | TIC v8.2, Gaia DR3 |
| Distance | 57.4 pc (parallax 17.42 mas) | Gaia DR3 |
| Star size and mass | 0.166 R☉, 0.137 M☉, 2,914 K | TIC v8.2 |
| Period | 11.718178 ± 0.000017 d | transit fit |
| Mid-transit time | BJD 2458329.5266 ± 0.0022 | transit fit |
| Depth | 2.36% | transit fit |
| Duration | about 1.1 h | search |
| Planet/star size ratio | 0.154 ± 0.009 | transit fit |
| Planet radius | about 2.8 ± 0.2 R⊕ | ratio × TIC radius |
| Orbit size | 67 ± 8 star radii (0.052 AU) | transit fit |
| Impact parameter | 0.5 ± 0.2 | transit fit |
| Star density from the transit | 42 (+18/−15) g/cm³ | transit fit |
| Star density from the catalogue | 42 g/cm³ | TIC mass and radius |
| Sunlight received | about 0.7× Earth's | derived |
| Equilibrium temperature | about 250 K | derived, zero albedo |
| Transits observed | 60 in the searched data, plus about 25 more in Dec 2024 – Jan 2026 | |

The transit fit uses a limb-darkened model (batman, quadratic coefficients 0.3 and 0.4) with an MCMC (emcee) on the full-cadence SPOC light curve. Each cadence is modelled as a time-average over its exposure.

The figure at the end of this document shows the folded light curve, odd versus even transits, the full orbit, and each observing season separately.

The mass is unknown. A typical 2.8 R⊕ planet weighs about 7–8 Earth masses. That would make the star wobble at about 8 m/s, which is measurable in principle but hard for such a faint star.

(The CTOI draft in this folder uses a later refit: P = 11.718181 ± 0.000018 d, T0 = BJD 2458329.5262, duration 1.40 h first to fourth contact.)

## Stress tests: trying to kill it

Most transit-like signals turn out to be something else: two stars eclipsing each other, a dimming star next door, or an instrument artefact. Each test below targets one of those explanations.

| Test | What would kill it | Result |
| --- | --- | --- |
| Is it the right star? Pixel-level fit across 45 sectors of TESScut images, modelling every Gaia star nearby | The dip sits on a neighbour | **Passed.** The dip sits on the target at 18.9σ, with the expected 2.4% depth. The brighter neighbours at 41–48" show 0–1σ. The same method correctly places known planets TOI-1680 b (18.9σ) and TOI-5728 b (5.1σ) on their stars, and it caught three fakes (next section). |
| Is it really this small star? Star density from the transit's shape versus the catalogue | A background star, or a bigger host, gives the wrong density | **Passed.** 42 (+18/−15) g/cm³ from the transit; 42 g/cm³ from the catalogue. |
| Eclipsing binary, test 1: odd versus even dips | Two different stars give alternating depths | **Passed.** They agree within 0.6σ. |
| Eclipsing binary, test 2: secondary eclipse | A star companion would show a second dip | **Passed.** No dip at half-phase or anywhere else in the orbit. |
| Eclipsing binary, test 3: shape | A grazing binary gives a V shape | **Passed.** Flat-bottomed, impact parameter 0.5 ± 0.2. |
| Does it predict the future? Ephemeris from 2018–2023 data, checked on sectors 87–98 (Dec 2024 – Jan 2026) that the search never used, with independent photometry | Missing or shifted dips | **Passed.** Dips appear on time in every new sector (Dec 2024 to Jan 2026), combined depth 2.46 ± 0.13%. One sector (95) reads deeper (8.6%), most likely a photometry problem in my crude cut-out aperture. The ephemeris holds over 7 years (about 230 orbits). |
| Consistent over time | Depth changes, or the signal is carried by a few events | **Passed.** Similar in all three seasons; no single transit carries more than 4% of the signal. |
| Starspots or instrument artefact | Same period as rotation; signal appears with flux flipped | **Passed.** No rotation signal at this period. With the data flipped upside down, the best false signal scores 7.6 against the candidate's 127. |
| Unresolved companion star | Gaia sees a wobbling or double source | **Passed so far.** Gaia RUWE is 1.09 (normal) and Gaia lists no binary solution. A companion closer than about 1" cannot be excluded without high-resolution imaging. |
| Already known? | Listed anywhere | **Clean.** Not in ExoFOP TOI or CTOI lists, not in the NASA Exoplanet Archive, no SPOC TCE in any of 244 TCE releases (sectors 1–108). ADS full-text finds no paper naming it under TIC, Gaia or 2MASS names. SIMBAD has only the Gaia nearby-stars catalogue (GCNS). |

**Extra checks added 25 Nov** (borrowed from the open-source Refute framework's test list; Refute itself can't run here because it only reads 2-minute data):

- **Leave-one-season-out:** each observing season was hidden in turn and predicted from the other two. Dips appear where predicted in every hidden season (12.7σ, 20.7σ, 15.8σ), and nothing appears at the opposite phase.
- **Period aliases:** half the period is ruled out, because nothing appears at phase 0.5. Double the period is ruled out too, because odd and even dips are equal.
- **Aperture test:** relative depth is largest in the smallest aperture on the star and shrinks as the aperture grows. The missing light levels off at 2.7 e⁻/s, which is exactly 2.4% of the target's own predicted brightness. That is what a dip on the target should do.
- **Eclipsing-binary catalogues:** nothing within 60" in VSX, the TESS EB catalogue (Prša+2022), the TESS Ten Thousand EB catalogue (Kostov+2025), or Gaia DR3 variability.

**Why it was missed.** At TESS magnitude 15.3 the star is fainter than the official full-frame searches prioritise. Each single transit is only about 1–2σ in the 30-minute data, so it takes several years of stacking to make the signal obvious.

## The other signals

**Two weak signals kept as low-confidence candidates.** Both are possibly Earth-sized.

| Star | Period | Depth | Size if planet | Evidence for | Concerns |
| --- | --- | --- | --- | --- | --- |
| TIC 167088080 (M3.5, 64 pc) | 0.97995 d | 930 ppm | about 1.0 R⊕ | Seen in all 3 seasons; independent TESScut photometry gives the same depth; the 2025 sectors the search never used show it on schedule (960 ± 190 ppm, 5σ) | Pixel test favours the target only weakly (2.4σ); no neighbour shows it |
| TIC 289623211 (M3.5, 41 pc) | 2.30312 d | about 450 ppm | about 0.7 R⊕ | Seen in all 4 seasons; confirmed at 6.2σ in independent SPOC 2-minute data; flipped-data test passes | NASA's own 2-minute search did not trigger on it (it sits under their threshold); pixel test inconclusive; ultra-small, so the most likely to be a statistical fluke |

**Three signals killed by the pixel test.** In each case the dip sits on a fainter star nearby, not on the red dwarf. These are most likely background eclipsing binaries.

| Star | Period | Where the dip really is |
| --- | --- | --- |
| TIC 353875121 | 32.31 d | Gaia DR3 2152640018233483392, 25.5" away, a distant G = 17.2 star eclipsing by about 20%. NASA's pipeline saw the same offset (27"). Painful, because as a planet it would also have sat in the habitable zone. |
| TIC 229479346 | 4.92 d | Gaia star G = 17.9, 32.7" away (9.3σ there, −0.1σ on the target) |
| TIC 167723381 | 2.09 d | Gaia star G = 16.3, 49" away (4.2σ there, −0.7σ on the target) |

## Limits and next steps

**Limits.**

- The search covered only red dwarfs with 20 or more sectors, and periods of 0.5–40 days. It is not a complete census: 6 of 58 known planets in the sample were missed.
- Star sizes come from the TESS Input Catalog, so the planet size carries that catalogue's uncertainty (about 0.2 R⊕ here).
- TESS pixels are 21" wide. Gaia rules out other stars down to about 1", but not a faint companion closer than that.
- The TESScut photometry used for the 2025 check is a simple aperture, not a full pipeline.

**What would move this forward.**

1. **Submit TIC 38699429.01 as a CTOI on ExoFOP.** ExoFOP is the community list that observers use to pick targets. Its rules (checked 25 Nov 2026) accept only candidates already published in a refereed journal; a short AAS research note does not qualify for this kind of work. A ready-to-use entry is drafted in [CTOI_TIC38699429_draft.md](CTOI_TIC38699429_draft.md). The practical routes are to ask the ExoFOP/TESS team, to find a professional collaborator, or to write a refereed paper.
2. **Ground-based transit photometry** (for example through TESS follow-up groups) would check the depth in other colours. A real planet looks the same depth at every wavelength.
3. **High-resolution imaging** to exclude a close companion.
4. **Radial velocity** in the near-infrared, to measure the mass and confirm the planet. This is the step that turns a candidate into a planet.

## Later checks (25 Nov, after this report was first written)

- **TRICERATOPS false-positive probability.** Two runs gave 17% and 19%, mostly from "a nearby star is the eclipsing binary" scenarios. Those would need 6.6 to 16% eclipses on neighbours that the pixel test shows flat, so they are excluded. What remains on the target is about 7%, mostly "a planet around an unseen companion star". The tool needed two local patches to run; see [scripts/TRICERATOPS_PATCHES.md](scripts/TRICERATOPS_PATCHES.md). Raw output: `data/triceratops_run1.txt`, `data/triceratops_run2.txt` (script `scripts/tri.py`).
- **Old photographs.** The star moves 0.16" a year. A 1983 survey plate shows nothing at the spot it occupies today, so no background star is hiding behind it ([figures/38699429_archival.png](figures/38699429_archival.png), `scripts/dssplot.py`). No star shares its motion within 1 degree.
- **Star size cross-check.** The infrared brightness (2MASS Ks = 12.41) gives 0.166 R☉, the same as the catalogue.
- **Second planet.** With the known transits masked, a fresh search finds nothing above the noise level. It would have caught planets bigger than roughly 2 Earth radii with periods under 15 days (`scripts/second.py`).
- **Transit timing** is steady within ±2 minutes across seasons, so no sign of a hidden planet tugging on it.
- **Future data.** TESS will not look at this star again until about late 2028. Gaia's next data release (DR4, 2 Dec 2026) will be checked for Gaia measurements taken during a transit and for signs of a companion star.

An independent falsification pass is in [falsify/REPORT.md](falsify/REPORT.md).

## Figure

**Folded light curve of TIC 38699429.** Top left: all transits stacked, binned (black). Top right: odd versus even transits. Bottom left: the full orbit, showing no secondary eclipse. Bottom right: each observing season (2018–19, 2020–21, 2022–23) separately.

![TIC 38699429 folded TESS light curve](figures/38699429.png)
