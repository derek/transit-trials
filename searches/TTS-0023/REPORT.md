# Adversarial pass on the strongest survivors, 26 November 2026

**In one line:** eight of our strongest finds were given tests they had never had. None was ruled out. Two open
caveats were closed, one was narrowed, several "could not measure" gaps were filled, and one small unexplained
excess turned up on TOI-7552.01.

This was a second opinion by a different model from the ones that ran the earlier tests (recorded in `provenance.json`), working from the data and the case files.
It did not rerun the existing tests. It looked for ways a find could be wrong that those tests do not cover.
Every number below is recomputed from raw output; [`data/results.json`](data/results.json) collects them and names
the files they come from.

## What was new in this pass

| New check | The question it asks | How |
|---|---|---|
| **Aperture-size test** | Is the missing light where the star is, or a pixel or more away? | Our own photometry of the raw TESS images in circles of growing size, plus a circle centred on each suspect neighbour. A fake dip is planted on the target and 1 and 2 pixels away to show what each case looks like. Error bars are the scatter of the same measurement at points in the orbit with no transit. |
| **Other telescopes' archives** | Does a sharper, independent telescope see the same thing? | ZTF (ground survey, 2 arcsecond sharpness) for the two eclipsing binaries; archived DECam exposures for TIC 38699429. |
| **Known by position** | Is it already published under another name, or has someone already taken a spectrum or a sharp image? | SIMBAD and VSX searches by position, SIMBAD's paper list, an ADS full-text search on every name, and ExoFOP's per-star records. |
| **How deep would the neighbour's eclipse be?** | Could the close neighbour physically do it? | Brightness arithmetic from Gaia. |

## Results, star by star

| Find | What we tried | What happened | Verdict |
|---|---|---|---|
| **TIC 38699429.01** (habitable-zone sub-Neptune candidate) | Aperture test on 41 sectors; DECam archive; position search | The missing light is on the target (share inside one pixel 0.57; planted on target 0.50 ± 0.03, one pixel away 0.34 ± 0.03). The four stars 41 to 59 arcseconds away hold only the target's spill-over. DECam has 72 exposures but none within 3 hours of a transit, so that check is unmeasured. Nothing new in the literature. | Survives, unchanged. The open question is still an unseen companion star within about 1 arcsecond. |
| **TOI-7552.01** | Aperture test on 27 sectors; circle on the star 60 arcseconds away that the earlier pixel fit could not exclude | That star is now excluded: 0.01 ± 0.13 units of missing light on it, where about 2.7 would sit if it were the source. The dip is on the target at 13 times the null scatter. **New loose end:** 0.46 ± 0.09 units appear 30 to 75 arcseconds east, where about 0.1 is expected and no catalogued star could cause it. | Survives. One caveat closed, one small new one. |
| **TOI-7766.01** | Our own photometry as a second pipeline; per-season check; aperture test | The dip is in our own photometry in all four seasons (8.9, 5.3, 5.5, 11.1 times the null scatter). Stars a pixel or more away are excluded (0.56 against 0.32 ± 0.02). | Survives. Two "could not measure" gaps filled. |
| **TIC 402710280.01** (someone else's candidate) | Arithmetic on the star 2 arcseconds away; aperture test; literature | The close neighbour is 350 times fainter, so it would need to lose 74% of its light at each dip; two ordinary stars cannot exceed 50%. Stars 26 to 60 arcseconds away are excluded by the aperture test. The author's paper is now also on arXiv. | Survives. Caveat narrowed, not closed: only a sharp image closes it. |
| **TIC 193980106** (single transit) | SIMBAD (unreachable before); aperture test | SIMBAD lists the star with no papers. The nearest known eclipsing binary is 165 arcseconds away and about 2,000 times fainter. Missing light is centred on the target; a source two pixels away is excluded, one pixel away only disfavoured by this test. | Survives, unchanged. Still one dip. |
| **TIC 53820968** (eclipsing binary) | ZTF; position search | ZTF caught only 4 exposures in eclipse: 0.035 ± 0.015 magnitudes fainter, where 0.05 is expected. Right direction, too thin to count. Not catalogued by position. | Survives, unchanged. |
| **TIC 64143368** (eclipsing binary) | ZTF, which separates it from the two bright neighbours | ZTF sees this star itself fade by 0.440 ± 0.007 magnitudes in primary eclipse (188 exposures) and 0.36 to 0.41 in the secondary. The earlier worry, a light centroid 4 arcseconds south, is settled: the eclipses are on this star. | Survives. Pixel caveat closed. The possible companion closer than 1 arcsecond stays. |
| **TIC 300560295** (triple-star candidate) | Position and literature search; ExoFOP records | The eclipsing pair is already in the 2022 TESS eclipsing-binary catalogue; no one has claimed a third star. A SOAR speckle image from 2019 shows no companion, which a 6-year orbit (about 0.02 arcseconds) would not show anyway. Spectra exist in GALAH, APOGEE and TESS-HERMES that could be checked for a third set of lines. | Survives, unchanged. |

"Units of missing light" are electrons per second on the TESS detector.

## The one thing that needs a second look: TOI-7552.01's eastern excess

The dip itself is firmly on the target: 2.51 ± 0.31 units within 32 arcseconds, and nothing at the position of the
star that was the open worry. But the strip 30 to 75 arcseconds east holds 0.46 ± 0.09 units, against 0.14 to the
west and 0.08 to the south. Gaia's only source in that direction is magnitude 21, far too faint. So there is no star
there that could be dimming in step with the target, which makes an image artefact the likely explanation, but it
has not been explained. It is roughly a tenth of the signal and 3 to 4 times the null scatter, with four directions
tried. It is recorded as a caveat on the case, and a ground-based transit light curve would settle it.
Source: [`data/skymap_null_phases_235057120.json`](data/skymap_null_phases_235057120.json).

## What this pass could not test

- **TIC 38699429.01 in another telescope's data.** No archived DECam exposure falls in a transit. ASAS-SN was unreachable
  from this sandbox, and the star is too faint for it anyway.
- **Companions closer than about 1 arcsecond** (TIC 38699429, TIC 402710280, TIC 64143368). No public data resolve them.
- **The triple's third star directly.** The archived spectra were not downloaded.
- **Neighbours closer than about two-thirds of a pixel** (14 arcseconds). The aperture test is blind there; the earlier
  pixel fits cover them.

## A test idea that was dropped

Gaia's published brightness error grows when a star varies, so it looked like a way to tell which star in a blend is
eclipsing. It failed its own check: TIC 64143368, which ZTF shows fading by 0.44 magnitudes, barely registers. It was
not used for any verdict. Details in [`PROCESS_NOTES.md`](PROCESS_NOTES.md).

## Suggested next steps

1. Promote the aperture-size test into the shared toolkit as a gate. That is a testing-flow change (frozen cutoff from a
   null run, a go-red test, the deep scorecard), so it should be its own pull request.
2. Check the GALAH and APOGEE spectra of TIC 300560295 for a third set of lines.
3. Ground-based transit photometry of TOI-7552.01 and TIC 38699429.01 remains the most decisive single observation.

## Files

- `scripts/apdepth.py`, `scripts/apcal.py`: aperture-size test and its null-phase calibration. `scripts/skymap*.py`: the
  sky map of missing light for TOI-7552.01. `scripts/seasons_7766.py`: per-season check.
- `scripts/ztf_eb.py`, `scripts/cat1.py`, `scripts/simbad.py`, `scripts/simbad_refs.py`, `scripts/ads_fulltext.sh`:
  archive and catalogue checks. `scripts/write_verdicts*.py`: rows added to the shared verdicts table.
- `data/`: raw outputs (`apcal_<TIC>.json`, ZTF light curves, DECam epochs, SIMBAD, ADS and ExoFOP results).
- TESS cut-outs are bulk data and stay on local disk; `scripts/getcuts.py` fetches them again through `lccache`.
- Verdicts table runs: `2026-11-26_adversarial-pass-2026-11-26_e367f7` (first pass; its pixel-level rows are marked
  superseded) and `2026-11-26_adversarial-pass-2026-11-26-v2_4a96ed` (calibrated).
- Lists used: SIMBAD, VSX, ADS and ExoFOP queried 2026-11-26 (UTC); Gaia DR3 through the Heidelberg mirror.
