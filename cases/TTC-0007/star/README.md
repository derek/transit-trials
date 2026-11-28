# The star TIC 38699429: a profile

A small, cool red dwarf 57 parsecs (about 190 light-years) away, the host of candidate TIC 38699429.01. This page collects what public data say about the star itself. Every number below was recomputed from the files in [`data/`](data/) on 26 November 2026; nothing was copied from a summary. Labels: **measured** (from data), **estimate** (an inference with stated assumptions), **not found** (looked for, with the depth of the search).

## In one paragraph

It looks like an ordinary, fairly old, fairly quiet red dwarf. TESS sees no starspot spin between half a day and 13 days, no X-ray telescope has detected it, and Gaia's spectrum shows no H-alpha emission, all of which point away from a young, fast-spinning star. It does flare now and then: four short flare-like brightenings sit on the star in 643 days of TESS data. Its motion through the Milky Way most likely puts it in the thin disk, and a rough age is several billion years. No other star shares its motion, so it has no wide companion. A close companion within about 1 arcsecond is still possible (see the case page).

## Basic properties (already on the case page)

| Property | Value | Source |
| --- | --- | --- |
| Type | M5 red dwarf, about 2,960 K | [`../paper/data/stellar.json`](../paper/data/stellar.json) (2,961 K from Gaia colour, 2,970 K from 2MASS Ks) |
| Size, mass | 0.166 Sun radii, 0.137 Sun masses | same file (Mann et al. 2015, 2019 relations) |
| Distance | 57.4 pc | Gaia DR3 parallax 17.418 ± 0.061 mas |
| Brightness | TESS 15.27, Gaia G 16.80, 2MASS Ks 12.41 | TIC v8.2, Gaia DR3 |
| Motion on the sky | 0.160 arcsec per year | Gaia DR3 (pmRA 159.6, pmDec 15.9 mas/yr) |

## Spin (rotation period): not found between 0.5 and 13 days

**What was done.** A periodogram of each of the 31 TESS-SPOC sectors (PDCSAP flux, transits masked, 30-minute bins, flares clipped), then fake starspot waves planted in the real data to see what could have been found ([`scripts/rot.py`](scripts/rot.py), [`scripts/rot2.py`](scripts/rot2.py)).

- No period repeats from sector to sector. The strongest single-sector peaks (6.9 days in sector 1, 14 days in sector 67) do not appear in the other 29 sectors ([`data/rot_sectors.json`](data/rot_sectors.json)).
- **The 6.54-day cycle is noise.** It came from one periodogram of all sectors stitched together, where it is the 5th of several equal peaks (power 0.0013; the top peak, at 2.85 days, is just as weak). In single sectors the power at 6.54 days is near zero ([`data/rot_inj.json`](data/rot_inj.json)).
- **Sensitivity.** A starspot wave of 0.3% (half peak-to-trough) is recovered in 74-90% of sectors at every period tried from 0.5 to 13 days; 0.5% in 90-97%; 0.2% in only 10-35% ([`data/rot_inj.json`](data/rot_inj.json)). Spotted red dwarfs typically vary by 0.5-1% (Newton et al. 2016, ApJ 821, 93), so a fast-spinning, spotty star would very likely have been seen.
- **Limits.** Spins slower than about 13 days cannot be measured with TESS: the satellite's own 13.7-day orbit leaves larger drifts in the raw (SAP) light curve than any slow starspot signal, and the corrected light curve removes slow trends. Ground surveys that could measure a slow spin do not reach this star: ZTF does not cover declination −62°, and the star is too faint for ASAS-SN. A fast spin with very small spots, or seen pole-on, would also be missed.

## Flares: 4 on the star in 643 days

**What was done.** Every brightening more than 5σ above a 6-hour running median in the PDCSAP light curve, using all good cadences plus those SPOC flagged as "impulsive outliers" (flag 512, which is where most short flares end up). The same rule on the flipped light curve gives the false-alarm count. Each event was then checked in TESScut pixel images to see which star brightened ([`scripts/flares2.py`](scripts/flares2.py), [`scripts/flarepix.py`](scripts/flarepix.py), [`scripts/summarize.py`](scripts/summarize.py)).

| Sector | Time (BTJD) | Exposure | Peak | Energy (TESS band) | Where |
| --- | --- | --- | --- | --- | --- |
| 29 | 2105.373 | 10 min | +8.6% | 7.8 × 10³¹ erg | unclear (1.2 px off) |
| 31 | 2160.887 | 10 min | +6.9% | 6.2 × 10³¹ erg | another star (5.6 px off) |
| 33 | 2209.497 | 10 min | +9.6% | 7.1 × 10³¹ erg | **on the target** |
| 33 | 2212.525 | 10 min | +24% | 1.9 × 10³² erg | **on the target** |
| 39 | 2367.163 | 10 min | +10.5% | 7.8 × 10³¹ erg | another star (1.9 px off) |
| 65 | 3094.973 | 200 s | +16.5% | 4.1 × 10³¹ erg | unclear (too weak in pixels) |
| 67 | 3126.725 | 200 s | +17.6% | 4.4 × 10³¹ erg | **on the target** |
| 67 | 3132.323 | 200 s | +47% | 1.2 × 10³² erg | **on the target** |
| 67 | 3134.839 | 200 s | +27% | 6.6 × 10³¹ erg | another star (2.5 px off) |

Source: [`data/flare_summary.json`](data/flare_summary.json), [`data/flarepix.json`](data/flarepix.json). One TESS pixel is 21 arcseconds; brighter stars 41-48 arcseconds away share the target's aperture, which is why some events sit elsewhere.

- **Count.** 9 events on the real light curve against 1 on the flipped one (and that one sat on another star). 4 sit on the target: **about one every 160 days** (90% range: one every 70 to 470 days).
- **Completeness.** Fake flares planted in the data ([`scripts/flareinj.py`](scripts/flareinj.py), [`data/flare_injection.json`](data/flare_injection.json)) are found 96-100% of the time at an energy of about 10³² erg (equivalent duration 80 s) in the 10-minute and 200-second sectors, 52% in the 30-minute sectors, and all of them at 2 × 10³² erg. Below about 5 × 10³¹ erg almost none are found. So small flares are certainly more common than this count.
- **Caveat.** Every event lasted a single exposure. Flares on stars this small are often that short, but a cosmic-ray hit on the right pixel cannot be ruled out for any one of them.
- **Energies** use the star's quiet brightness in the TESS band, 1.24 × 10³⁰ erg/s, from TESS magnitude 15.27 (zero point from Sullivan et al. 2015, ApJ 809, 77) and the Gaia distance.
- **Compared with similar stars (estimate).** In a complete sample of 0.1-0.3 Sun-mass stars within 15 parsecs, Medina et al. (2020, ApJ 905, 107) found two groups: active stars with H-alpha emission flare above 3.16 × 10³¹ erg about 0.05 times a day, while the quiet majority show almost no flares (below 0.00014 a day). Scaling with their measured flare-size distribution, this star's two flares above 1.2 × 10³² erg correspond to about 4 times fewer big flares than the active group and at least 80 times more than the quiet limit, if both events are real flares. It sits between the groups.

## Activity signs from catalogues

All look-ups on 26 November 2026, with a positive control (a known X-ray star) to show each catalogue query can come back non-empty ([`scripts/cats2.py`](scripts/cats2.py), [`scripts/cats3.py`](scripts/cats3.py), [`scripts/erosita.sh`](scripts/erosita.sh), [`scripts/xray.py`](scripts/xray.py)).

- **X-rays: not found.** No source in eROSITA's eRASS1 catalogue (Merloni et al. 2024, A&A 682, A34) or its deeper three-scan eRASS:3 catalogue (nearest source 60 arcseconds away), ROSAT 2RXS, XMM-Newton 4XMM-DR13, or Chandra CSC 2.1. Controls: AB Doradus is found in eRASS1, eRASS:3 and 2RXS; Proxima Centauri in 2RXS, 4XMM and CSC. eROSITA's upper limit at the star (eRASS:3, 1,711 s exposure, 0.2-2.3 keV; method of Tubín-Arenas et al. 2024) is 1.7 × 10⁻¹⁴ erg/s/cm², so the star's X-ray power is **below about 1/1,000 of its total output** (L_X/L_bol < 9.7 × 10⁻⁴, using the TIC luminosity 0.0018 Suns). The most active red dwarfs sit near 1/1,000 ("saturated", Wright et al. 2011, ApJ 743, 48), so this rules out only the very most active state, and only just ([`data/xray_summary.json`](data/xray_summary.json)).
- **Ultraviolet: not found.** GALEX observed this patch (327 sources within 10 arcminutes in GUVcat, Bianchi et al. 2017), but none is at the star's position. A distant, cool, faint star is hard for GALEX, so this is a weak limit ([`data/catalogue_controls.json`](data/catalogue_controls.json)).
- **H-alpha: no emission seen (weak evidence).** Gaia DR3's automatic measurement from its low-resolution red spectrum gives an H-alpha pseudo-equivalent width of **+0.54 ± 0.14 Å**, after Gaia's correction for blended molecular bands; negative would mean emission. Gaia's documentation warns that this number is hard to interpret for the coolest stars. No proper spectrum exists: the star is too far south for LAMOST and too faint for RAVE or GALAH ([`data/gaia_neighbours.json`](data/gaia_neighbours.json), `astrophysical_parameters`).

## Metallicity: no reliable value

The XP-spectrum catalogues of Andrae et al. (2023) and Zhang et al. (2023) have no entry for it. Gaia DR3's multiple-star fit gives [M/H] = −0.20, but that same fit puts the star at 202 pc instead of the measured 57 pc, so it is not a usable measurement ([`data/catalogues.json`](data/catalogues.json), [`data/gaia_neighbours.json`](data/gaia_neighbours.json)). The star is 0.34 magnitudes brighter than typical for its colour (case page); higher-than-average metallicity is one possible reason, an unseen companion another.

## Motion through the Galaxy (estimate)

Its sideways speed is **43.7 km/s** (Gaia proper motion and distance). Gaia has no radial velocity for it (too faint), so the full 3-D motion is unknown. Using the Bensby et al. (2014, A&A 562, A71) population recipe ([`scripts/kin.py`](scripts/kin.py), [`data/kinematics.json`](data/kinematics.json)):

- If its line-of-sight speed is between about −20 and +70 km/s, it belongs to the **thin disk**, the Milky Way's main star-forming disk. Beyond about −35 or +85 km/s it would look like a thick-disk star; thick-disk stars are older.
- Over a typical spread of nearby-star velocities (assumed: centred on 0, spread 30 km/s), the odds come out **76% thin disk, 10% in between, 14% thick disk**.

## Age (estimate)

**Probably several billion years old.** This is a rough inference, not a measurement. No fast spin and no detected X-ray or H-alpha activity point that way, and the likely thin-disk motion fits a star of any age up to about 10 billion years. Medina et al. (2022, ApJ 935, 104) found that stars like this spinning faster than 10 days are 2.0 ± 1.2 billion years old on average and those spinning in 10-90 days 5.6 ± 2.7 billion years. We have not measured the spin, only excluded a fast, spotty one, so this places the star in the older group by likelihood, not by proof. The occasional flares say it is not completely inactive.

## Neighbours and companions

- **No wide companion.** Among 35 Gaia DR3 stars within 2 degrees (about 2 parsecs across at this distance) that lie between 42 and 83 pc, none moves like this star (within 2 mas in parallax and 20% in proper motion). The El-Badry et al. (2021) catalogue of 1.3 million wide pairs has no entry for it ([`data/gaia_neighbours.json`](data/gaia_neighbours.json), [`data/catalogues.json`](data/catalogues.json)).
- **Stars within 1 arcminute.** Seven, all far behind it (parallaxes 0.3-1.7 mas, so hundreds to thousands of parsecs). The closest is Gaia DR3 4676612459222599424, G = 20.1, 16.9 arcseconds away at the 2016 position (14.4 arcseconds at the TESS-era position used in the pixel tests). The brightest, at 43-49 arcseconds, are G = 14.9-15.6.
- **Close companion.** Gaia sees a single, steady star (RUWE 1.09, no multi-peak images), but a companion closer than about 1 arcsecond can't be excluded; that is the open caveat on the case page.

## What would add most

A spectrum (H-alpha strength, radial velocity, and so the Galactic orbit and metallicity), and a long ground-based light curve to measure a slow spin. Both need telescope time outside this project.

## Reproducing

Run the scripts from `data/` (`python3 ../scripts/<name>.py`). Light curves and TESScut cut-outs come through `lccache` (TESScut via [`scripts/cut.py`](scripts/cut.py)); VizieR through the Harvard mirror (vizier.cfa.harvard.edu, since the Strasbourg host returned 404 through this environment's proxy); Gaia through the Heidelberg TAP; eROSITA through erosita.mpe.mpg.de/erodat. Versions and file hashes are in [`provenance.json`](provenance.json).

These are information-only measurements about the star; none of them is a pass/fail test of the candidate, and none changes its verdict.
