# Exocomets and crumbling planets: two searches, two clean negatives

*26 November 2026. AI-assisted (Claude, model `claude-opus-5-5`); every number below is recomputed from raw output by `scripts/headline.py` and listed with its source in [numbers.md](numbers.md).*

## What we looked for

Most planet searches look for dips that repeat with the same depth and a symmetric shape, and throw away anything else. Two kinds of real objects make exactly the dips those searches discard:

- **Exocomets.** A comet passing in front of its star makes a single, lopsided dip: the head blocks light suddenly, then the long tail lets the light come back slowly. Seen around Beta Pictoris by TESS (Zieba et al. 2019) and around a handful of other stars.
- **Crumbling (disintegrating) planets.** A small rocky planet so close to its star that it is boiling away. It trails a dust cloud, so its dips repeat on a fixed short period but change depth from orbit to orbit, and often have a tail after the dip. Known examples: KIC 12557548 b, K2-22 b and, found in TESS, BD+05 4868 Ab (Hon et al. 2025).

## The two searches

| | Exocomets | Crumbling planets |
|---|---|---|
| Stars | 8,371 bright A and F stars (TESS mag 5-8, within 150 pc). Comets have mostly been seen around this kind of star | 1,795 K dwarfs brighter than TESS mag 11 with 10+ sectors (the brighter part of planet run 3's sample). Known crumbling planets orbit K and early M dwarfs |
| Data | TESS-SPOC full-frame light curves, all sectors (36,974 star-sectors searched). Sectors 1-26 were already searched by Norazman et al. (2025); sectors 27 onward had not been | TESS-SPOC full-frame light curves, 39,517 star-sectors |
| Detector | A comet-shaped template (sudden start, slow exponential recovery) slid along each sector, after removing the star's own pulsations | Box search for repeating dips at 0.33-3 days, scored per sector and added up, so a planet whose dips come and go still adds up |
| Noise bar | Same search on upside-down light curves: strongest fake event after all checks scored 52.1 | Same: strongest upside-down signal ratio 4.33 |
| Checks | data gaps, momentum dumps, stray light, background and position shifts, raw (SAP) flux, flares, other stars dipping at the same time, repeating dips (eclipsing binaries), lopsided shape | already known (TOI/CTOI/NASA TCE at any period ratio up to 10), secondary eclipse, flat outside the dip, size, duration, no single dip dominating |

## Results

**Exocomets: nothing above the noise bar.** 12 real dips passed every check; the strongest scored 33.7, below the bar of 52.1. The four strongest real dips of any kind are eclipses of known eclipsing binaries (V0923 Sco, AF Dra, and two stars NASA's pipeline already flagged), with symmetric, flat-bottomed shapes, not comet tails ([figures](figures/)).

**Crumbling planets: nothing new.** 179 signals on 44 stars scored above the noise bar. 60 were already-known planets, candidates or NASA detections (on 25 stars), 57 had a secondary eclipse (eclipsing binaries), 18 were not flat outside the dip, and the last 44 (on 13 stars) were each one deep event that the search folds in at many trial periods. None survived.

**Both searches found the known answer when it was there.** The detector found the 2018 Beta Pictoris comet dip by itself (in the 2-minute light curve; the star is too bright for our sample), and the crumbling-planet search found BD+05 4868 Ab blind at 1.2719 days, with strongly changing depths and a trailing tail, and it passes every gate.

## How much could they have found?

- **Crumbling planets: good sensitivity.** 145 of 200 fake crumbling planets (variable depth, some with tails) hidden in real light curves were recovered and passed every gate (78% at 0.05-0.1% mean depth, 87% at 0.1-0.2%; deeper ones are lost more often to the "flat outside the dip" check). Ordinary steady planets shallower than about 0.07% are missed: none of the 7 known TOIs in range (200-730 ppm) cleared the bar.
- **Exocomets: poor sensitivity.** None of 400 fake comet dips (0.01-1% deep) cleared the bar of 52.1. A-type stars pulsate, and what is left after removing pulsations is enough noise that even a 0.5% comet dip on a quiet star scores only about 30. With the bar at the second-strongest upside-down event (28) instead, 9 of 106 dips at 0.3-1% would pass, still nothing shallower. The Beta Pictoris comet itself scores 11. **So this exocomet search could only have found comets several times deeper than any seen around Beta Pic; its negative result says little about Beta Pic-like comets.**

## Why the exocomet noise bar is high

The strongest upside-down event (TIC 231061242, sector 3) is a stellar flare: turned upside down, a flare's sudden rise and slow fade look exactly like a comet. We kept it in the noise bar on purpose (cutting it after looking would be tuning the bar), and say so here. Even at the lower bar of 28, nothing new passes: the only real dip above 28 is the known eclipsing binary V0923 Sco.

## What would make the exocomet search work

1. Fit the star's pulsations and the dip together, instead of removing pulsations first.
2. Use 2-minute or 200-second data where they exist (the Beta Pic dip is much clearer there).
3. A flare test that is the same in both orientations, so flares can't set the bar.

These are logged in [PROCESS_NOTES.md](PROCESS_NOTES.md).

## Side notes

- **TIC 307361219** (TYC 9193-00870-1, K dwarf, 120 pc) shows ~22%-deep eclipses about once per sector with shallow secondaries: a detached eclipsing binary that is not in the TOI, CTOI or NASA TCE lists we checked (fetched 26 Nov 2026). VSX and the literature were not checked for it (it is outside this search's goal).
- SIMBAD was unreachable during this run (returned an HTML error page); novelty was checked against TOI/CTOI/TCE lists and VSX only.

## Files

- [numbers.md](numbers.md): every headline number and the file it comes from.
- [PROCESS_NOTES.md](PROCESS_NOTES.md): every process step, what changed during the run and why.
- `data/`: target lists, event and peak tables, injection lists and results.
- `scripts/`: search, triage, injection and verdict scripts. Gates: [`tools/cometgates.py`](../../tools/cometgates.py); cutoffs: [`calibration/exocomet_gates_v1.yaml`](../../calibration/exocomet_gates_v1.yaml), [`calibration/crumbling_gates_v1.yaml`](../../calibration/crumbling_gates_v1.yaml); tests: [`tests/test_cometgates.py`](../../tests/test_cometgates.py).
- Verdicts table runs: `2026-11-26_exocomets-af-stars-150pc_{8b1f83,c7fcdb,3da22d}` and `2026-11-26_crumbling-planets-kdwarfs-t11_{d19437,ec4da9,f893cb}` (real, upside-down, injected).
