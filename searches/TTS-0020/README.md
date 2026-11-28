# Were three "likely close binaries" from the QLP run really new eclipsing binaries? (2026-11-26)

**In plain words:** the previous hourly run (PR #32, [`../mdwarf-north-cvz-qlp-2026-11-26/`](../mdwarf-north-cvz-qlp-2026-11-26/))
found three faint red dwarfs whose brightness rises and falls every day or less, and wrote that they were
*probably pairs of stars*. This run checked that claim. **None of them is an eclipsing binary.** In all three
the "dip" and the "second dip half an orbit later" are just the two low points of one smooth brightness wave,
the kind a spotted, fast-spinning star makes. One star is already in the variable-star catalogue (VSX); the
other two are not listed anywhere we could reach, but a spotted star is not a discovery worth claiming. Nothing
goes to an eclipsing-binary run.

## The three stars (numbers from `data/summary.json`, `data/lcan.json`, `data/coherence.json`, `data/xmatch_cache.json`)

| Star | Brightness wave | What it is | Already listed? |
|---|---|---|---|
| TIC 233580770 (T = 12.8, 107 pc) | every 0.3716 d, 3-11 parts per thousand | most likely a red dwarf spinning in 9 hours with starspots; a non-eclipsing, egg-shaped close pair (0.743 d) is not ruled out. Gaia separately sees it accelerating: an unseen companion on a long (years) orbit | not in VSX, Gaia variability tables, TOI/CTOI or SPOC TCE lists |
| TIC 233075746 (T = 13.0, 163 pc) | every 0.416 d (0.832 d for two spot groups), 1-6 ppt | starspots: the wave's timing slides all the way round and its size changes 6-fold between sectors | **yes**: VSX lists it as spotted variable ZTF J180508.24+635337.3 (BY Dra type, P = 0.8322 d) |
| TIC 353873238 (T = 13.0, 153 pc) | every 0.4808 d, 0.4-1.7 ppt (weak) | most likely starspots; a very low-mass companion's tidal stretching is not ruled out | not in VSX, Gaia variability tables, TOI/CTOI or TCE lists |

## How it was checked (cheapest first)

1. **Catalogues** (`scripts/xmatch.py`, `scripts/tap2.py`): VSX within 2' (HEASARC copy, via `lccache`), Gaia DR3
   variability and binary tables (`vari_summary`, `vari_classifier_result`, `vari_eclipsing_binary`,
   `vari_rotation_modulation`, `nss_two_body_orbit`, `nss_acceleration_astro`, `nss_non_linear_spectro`,
   `binary_masses`; Heidelberg mirror), TOI list (fetched 2026-11-26T02:34:21Z), CTOI list (2026-11-26T02:34:22Z),
   SPOC TCEs, and ADS full text for the TIC and Gaia ids (0 hits). **Not reached:** SIMBAD and VizieR (ZTF periodic
   variables, ASAS-SN variables, TESS eclipsing-binary catalogue) returned HTTP 404 through the session proxy, so
   `novelty.literature` is recorded as *unmeasured*, not passed.
2. **Shape of the folded light curve** (`scripts/lcan.py`, QLP `KSPSAP_FLUX`, 21-23 sectors each): the two low
   points per cycle are the same depth within 1-2 sigma and odd/even cycles agree (0.2-1.4 sigma); almost all of
   the variation is one sine wave at *half* the search period. An eclipse would be a short, sharp dip on a flat
   light curve; there is none.
3. **Is the wave steady for years?** (`scripts/coh.py`): fitted the wave's size and timing in every sector.
   An eclipsing or egg-shaped binary keeps both fixed; starspots grow, fade and drift.
   - TIC 233580770: timing steady to within about 6° (scatter over 23 sectors, 2019-2022), but size grew from
     6.6 to 11 ppt within one year. The changing size favours spots.
   - TIC 233075746: timing slid through a full cycle (scatter 78°), size 1-6 ppt: clearly spots.
   - TIC 353873238: timing scatter 28° (per-sector errors about 10°), size mostly 0.5-0.9 ppt: probably spots.

## Why the previous run called them binaries

The planet gates fold the light at the period the search found. A smooth wave at half that period then shows a
"dip" at phase 0 and an equally deep "secondary eclipse" at phase 0.5, plus a brightness wave at half the
period: exactly what the earlier README described. The secondary-eclipse gate was right to reject them as
planets; the extra step of calling them binaries was not. New process step (added to the guide): before calling a
secondary-eclipse failure a binary, check whether the fold is just a sine wave at half the period, and whether
its size and timing stay locked across sectors.

## Results in the verdicts table

Sample `close-binary-check-qlp`, run `2026-11-26_close-binary-check-qlp_0df7a7` (novelty, Gaia, odd/even,
`stellar.phase_coherence` (new, info only) and a final `verdict` row per star: *not a new eclipsing binary*).

## Leads left

- TIC 233580770 and TIC 353873238 are periodic variables with no catalogue entry we could reach. If Derek ever
  wants a VSX submission of uncatalogued spotted stars, they could go in a batch (needs his go-ahead; also check
  VizieR/ZTF first when it is reachable).
- TIC 233580770's Gaia acceleration solution (RUWE 8.3) means a second, slower companion; Gaia DR4 (Dec 2026)
  should give its orbit.

## Files

| Path | What |
|---|---|
| `scripts/xmatch.py`, `scripts/tap2.py` | catalogue look-ups (lccache; Gaia TAP) |
| `scripts/lcan.py` | fold, dip depths, odd/even, harmonic fit, per-sector depth |
| `scripts/coh.py` | per-sector size and timing of the half-period wave, period per TESS year |
| `scripts/record.py` | summary and verdict rows |
| `data/*.json` | raw outputs of the above |
| `provenance.json` | code version, inputs, packages, model |

Scripts read the QLP light curves through the shared cache (`lc.lightcurve(tic, 'qlp')`), so re-running them
re-downloads nothing that is cached; nothing bulky is committed.
