# TIC 445886244.01 (Gaia DR3 1218568950151657216)

**Status:** Lead from Gaia's own candidate list. Not a TESS candidate, not confirmed, not submitted anywhere.

**Who found what:** Gaia DR3 first listed this star as a possible transit host (Panahi et al. 2022, a catalogue
of Gaia candidates, not a planet paper). What this project adds is the TESS recovery and the vetting. As far as we
found (ADS, 27 Nov 2026), it has not been published as a planet candidate.

Gaia flagged this star as dipping every 1.4742 days. NASA's TESS pipelines made no light curve for it (it is faint,
TESS magnitude 14.0), so we measured it ourselves from four sectors of TESS images. The dip is there at exactly
Gaia's period, about 1.4% deep. It is not a NASA candidate, and we found no paper that names it.

If the dip is on this star, the body is about 10 Earth radii (about Jupiter's size), too big for our small-planet
gates, so it is a **lead**, not a candidate. The pixels put the dip on the target, the dip's shape roughly matches the
star's density, there is no second eclipse and no Gaia sign of a companion, and LEO-Vetter raises no flag. Our own
photometry is too noisy for the shape test, though, and TRICERATOPS still gives it a high false-positive chance
(about 30%), even with the neighbouring stars our pixel test excludes left out.

## Numbers

- **Period:** 1.47422 days (Gaia: 1.47421) (source: `searches/TTS-0041/data/deep_info/445886244.json`)
- **Dip depth:** 13,780 ± 340 ppm (1.4%) in our cutout photometry, 4 sectors, 43 dips (no correction for light from neighbours) (source: `searches/TTS-0041/data/deep_info/445886244.json`)
- **Dip length:** 2.2 hours (fit) (source: `searches/TTS-0041/data/deep_info/445886244.json`)
- **Size if on the star:** about 9.7 Earth radii (0.87 Jupiter radii) with our star size (0.80 solar radii) (radius ratio 0.112 ± 0.009) (source: `searches/TTS-0041/data/deep_info/445886244.json`)
- **Star:** K-type, 5,100-5,200 K, about 600 parsecs, TESS magnitude 14.0 (source: `searches/TTS-0041/data/sample_known.csv`)
- **TRICERATOPS FPP:** mean 0.30 over 20 runs (range 0.23 to 0.37); NFPP 0 (0 to 0), with the two neighbours our pixel test excludes left out (with every neighbour in, 28 Nov: FPP 0.58, 0.52 to 0.63; NFPP 0.41, 0.33 to 0.47). Assumes the dip is real and a typical target. (source: `searches/TTS-0041/data/deep_info/445886244_triceratops_v7_20runs_2026-11-29.json`)
- **Search score:** SDE 36 (cutoff 12.0; best upside-down signal 10.1) (source: `searches/TTS-0041/numbers.json`)

## Tests

| Test | Outcome | What was measured |
| --- | --- | --- |
| known | info | Not a TOI or CTOI, not a NASA confirmed planet, not in T16, no SPOC detection (lists fetched 26-27 Nov 2026). Listed by Gaia DR3 as a transit candidate. No paper names it (ADS, 27 Nov). |
| null_run | pass | Search score 36 against a cutoff of 12.0; no upside-down light curve in this sample passed the other gates above 10.1. |
| independent | pass | Gaia saw the dips with a different instrument at the same period (1.47421 days). |
| odd_even | pass | Odd dips 13,430 ± 490 ppm, even dips 14,860 ± 470 ppm: 1.3 sigma apart with the measured scatter. |
| secondary | pass | Half-way between dips: 560 ± 330 ppm, 1.7 sigma, below the 3-sigma limit. |
| seasons | pass | Seen in all three observing seasons (signal-to-noise 28.8, 22.6, 20.2). |
| rotation | pass | The star's strongest brightness cycle is about 15 days, unrelated to the dip. |
| density | pass | The dip's shape implies a star of density 0.83 ± 0.33 solar; we measure 1.74 ± 0.31 from Gaia (2 sigma apart, within the 3-sigma limit). |
| shape | unmeasured | Our cutout light curve is too noisy to rule out a large eclipsing body. |
| pixels | pass | In the TESS images (4 sectors) the target is the best source of the dip; the next-best star fits worse by Δχ² 133. |
| faint_neighbour | pass | 4 catalogued stars are bright enough to cause the dip if they were eclipsed; the pixels exclude all of them. |
| aperture | pass | The missing light sits on the target, not a pixel away (score 0.97 ± 0.07; recorded only). |
| second_vetter | pass | LEO-Vetter raises no false-alarm or false-positive flag. |
| fpp | fail | TRICERATOPS FPP 0.30 as the mean of 20 runs (range 0.23 to 0.37), NFPP 0, still far above the 0.015 validation line. Since 29 Nov 2026 the tool leaves out neighbours our pixel test clearly excludes (deep_tests_v7): here TIC 445886247 (12 arcsec) and TIC 445886248 (28 arcsec). With every neighbour in, the 28 Nov score was FPP 0.58 (0.52 to 0.63), NFPP 0.41 (0.33 to 0.47). This case prompted the change, so both are reported. |
| companion | pass | Gaia RUWE 1.01, no orbit, acceleration or eclipse solution. |
| gaia_rv_scatter | unmeasured | Too faint for a Gaia speed measurement. |
| gaia_eb_neighbour | pass | No Gaia eclipsing binary within 2 arcminutes. |

## Caveats

- Too big for our small-planet gates (8 Earth radii limit). A giant planet, a brown dwarf and a small star all look like this in a light curve.
- Only our own simple photometry from TESS images (3x3 pixels, no correction for neighbours' light); no NASA light curve exists.
- The shape test could not be done, and the measured dip looks somewhat V-shaped in the folded data.

## Next steps

- Proper photometry of the cutouts (fitting the star's image) to run the shape test.
- Radial velocities would settle planet against star, but the star is faint (Gaia G = 14.6).
- We send nothing to ExoFOP or anyone else without Derek's go-ahead.

Found by the search `searches/TTS-0041/` (see its README for every step and how to re-run it).
