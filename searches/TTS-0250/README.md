# TTS-0250: the 0.81-day signal on TIC 382619547 comes from a neighbouring eclipsing pair (ruled out)

**In plain words:** one tiny dip every 0.81 days on a young orange star in Crux (TIC 382619547) was the only real signal
in an earlier young-star search ([TTS-0087](../TTS-0087/)) that passed every cheap test. We checked it again on the newest
toolkit. **It is ruled out as a planet signal on this star.** The dip is not on this star. DIPLO's difference-image test
puts it on a much fainter star 38.7 arcseconds away (Gaia DR3 6054414809357211904, brightness G 15.1), and Gaia lists that
neighbour as an eclipsing pair with a 1.62757-day orbit, exactly twice the dip period (2 x 0.81378 = 1.62756). Two equal eclipses
per orbit give a dip every 0.81 days. Nothing here is a candidate or a new find.

Run 8 December 2026 (about 04:40 to 05:10 UTC; evening of 7 December, Pacific) by Claude (model `claude-sonnet-5-5`) for the project lead,
queue file Q-0023 (follow-up, slot 0). DIPLO **0.15.0**, release commit `46117199c493923a75551a62a27a29d1775143e2`
(newest official release on PyPI, `tools/hunt_diplo.py show`: source `pypi-latest`; the pin is also 0.15.0).

## What was checked (cheapest first)

| Question | Answer | Where it comes from |
|---|---|---|
| Is it already known? | Yes. NASA's 2-minute search (SPOC) logged it as a TCE at 0.813554, 0.813803 and 0.81461 d (three sectors); not a TOI or CTOI. ExoMiner++ (Valizadegan+2025, AJ 170, 287) scored the 0.8136-day TCE `382619547-2-S37` and labelled it **FP** (a machine-learning label, not a human ruling). | `known.for_star`; VizieR J/AJ/170/287/table13 (CfA copy; the Strasbourg endpoint answered 404 that hour) |
| NASA full-frame (FFI) report? | None exists for this star (MAST, fetched 2026-12-08T04:46:10Z). Informational. | `known.ffi_check` |
| Is it the star's spin? | No. The star is a known spotted variable (VSX: ASAS J121356-6255.1, type ROT, 14.38 d; Gao+2025 TESS list ROT, 14.49 d; our own spin 14.18 d). 0.8138 d is 17.4 spins, not a harmonic; `vet.rotation_alias` and `vet.spot_echo` pass. | `data/diplo_given/results.json`; `literature/literature_lookup.json` |
| Does the dip sit on the target? | **No.** Pixel test: the dip is on Gaia DR3 6054414809357211904 (dchi2 vs the target 14,017; 8 sectors). Median image offset 40.4 arcseconds (single-sector error 1.0"); NASA's own difference-image offsets for the same TCEs were 37 and 36 arcseconds (`tce_dicco_msky`). Our own aperture photometry agrees (only 0.14 of the missing light inside one pixel; a dip on the target would give 0.44). | `pixel.host`, `pixel.centroid`, `pixel.aperture_growth` |
| Is a neighbour an eclipsing pair at this period? | **Yes.** Gaia EB at 38.3" , G 15.06, Gaia period 1.6275703 d = 2 x the dip period. | `gaia.eb_neighbour` (`vetting_gates_v1`) |
| Other tests | 16 pass (including odd/even 2.02 vs cutoff 3, flatness 2.82 vs 3, LEO-Vetter). The two failures above are enough. Star contamination ratio 0.23. | `results.json` |

Upside-down control: DIPLO's mirror test (`G1_mirror`) is inside the run (2.18, within the cutoff). This is a single-star
follow-up, so no new sample-wide cutoff or planted fakes were run, and nothing was loosened. TRICERATOPS was not run: the
signal failed the pixel and Gaia tests, so it is not a survivor (AGENTS.md); not a pass either.

Two things not measured: the star has 5 more sectors (64, 65, 99-101) that DIPLO does not read yet, and
`shape.radius_ratio` was not measured (light curve too noisy). Neither changes the call.

## Verdict
**Ruled out.** (A signal from a neighbouring eclipsing binary.) The "listed in the catalogues" check also did the work: the
neighbour is already a Gaia eclipsing binary, so there is nothing odd to log as a curiosity.

## Hunch
Hunch: none this run.

## Suggested test improvements
None. The existing pixel test and Gaia eclipsing-neighbour test caught this signal. One note, not a weakness: the earlier
search (TTS-0087) called this signal "passes every cheap gate" because those cheap gates did not yet include the pixel and
Gaia neighbour tests; no change is needed.

Data: `data/diplo_given/` (DIPLO report, `results.json`, figures), `literature/` (ADS, SIMBAD, VizieR look-up, 30 of 30
answered, 36 papers on the star, none about a planet), `scripts/s01_verdicts.py` (verdicts rows, sample
`tic382619547-spoc-tce-followup-tts0250`).
