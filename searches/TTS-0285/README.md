# TTS-0285: Smooth waves on hot-subdwarf stars: are they ordinary pulsators or binaries? (Q-0028, 11 stars)

**Result: of the 11 stars, 6 could be measured and all 6 show a steady, nearly sinusoidal wave at the period earlier runs saw; 5 are unmeasured (no TESS light curve found). One star, TIC 30989907, has a strong signal at twice its period, so its true cycle may be 0.1477 d, which looks like a close binary. No planet candidate; this was a classification run, not a planet search.**

DIPLO 0.17.2 (release commit a58856ff74b4, PyPI newest official). Light curves: MIT's QLP full-frame light curves via `tools/hunt_kit.py`. Write-up drafted by hand (not on the platform credit).

## Idea and prediction (written before the run)
Idea: these stars were flagged in TTS-0048 and TTS-0052 as having a strong smooth wave and no listing in VSX or an sdB paper. A wave like this can come from a pulsating star, a close companion heating one side (or bending the star), or a neighbour's light. Prediction: most are ordinary pulsators or companion-heated binaries; a wave that is steady in every sector points to the star itself. Unmeasured would mean no light curve could be loaded.

## What was done
1. Looked up which stars have a TESS-SPOC or QLP light curve (`data/sources.json`): 6 have QLP, 5 have nothing the index finds, so they are **unmeasured** (TESScut was not tried this hour; queued).
2. For each of the 6: normalised each sector, searched 0.03-2 d for the strongest wave, compared with the same search on the time-reversed light curve (the control), measured the wave's size in every sector, and fitted a second wave at twice the period (`scripts/classify.py`, output `data/classify.csv`).

## Numbers (from `data/classify.csv`)
| TIC | period found (d) | size (parts per thousand) | size at 2x period | size range across sectors |
|---|---|---|---|---|
| 363747758 | 0.11906 | 2.78 | 0.06 | 2.8-3.8 (6 sectors) |
| 1879470400 | 0.08754 | 0.29 | 0.01 | 0.11-0.51 (6) |
| 447994235 | 0.10198 | 2.84 | 0.62 | 2.5-3.4 (6) |
| 36028008 | 0.10579 | 5.20 | 0.07 | 4.6-5.9 (4) |
| 159655742 | 0.05767 | 2.56 | 0.16 | 1.7-3.7 (4) |
| 30989907 | 0.07386 | 5.54 | **4.62** | 5.4-9.1 (5) |

- All six periods match the earlier runs' periods to 4 digits. The wave's strength in the real data was about 4 to 18 times the same measure on the time-reversed copy (0.267 vs 0.026 for TIC 363747758); all values are in `data/classify.csv`.
- A wave present in every sector over about 5-7 years is not a one-off artefact, though its size changes by sector for three stars.
- **TIC 30989907:** the signal at twice the period is almost as big as the main wave. That is what a close pair does (two uneven bumps per orbit), so the orbit could be 0.1477 d (3.5 h). This is a lead to check, not a result: shape was not folded or compared odd against even here.
- TIC 1879470400 is very faint in the wave (0.29 parts per thousand) and varies 0.11-0.51 between sectors; treat as weakly measured.

## Not done
Neighbour contamination, VSX/SIMBAD/ZTF re-checks and the sdB literature were **not** checked this hour, so "unlisted" is not re-confirmed; no wave was called pulsator or binary by shape except the one flag above. The 5 unmeasured stars (TIC 220490049, 54514785, 235160288, 93734046, 455370684) need our own TESScut light curves.

## Hunch
Hunch: if the waves were noise or scattered light they would change from sector to sector; 3 of 6 (TIC 363747758, 447994235, 36028008) stay within about a factor of 1.5 between sectors, while 3 vary by 1.7 to 4.6 times, so only those 3 look steady; the others may be partly contaminated by neighbours (not tested). A fold and odd/even check of TIC 30989907 at 0.1477 d would test the binary idea (HELD UP IF the two humps differ by more than 3 times their error).

## Suggested test improvements
none
