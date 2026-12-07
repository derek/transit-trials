# TTS-0184: Are Gaia's short speed-only orbits on bright stars mostly pulsating or spotted stars? (hunch test H-0166)

**Result: the hunch did not hold up. Only 18 of the 286 stars (6.3%, 95% range 4.0-9.7%) are listed as pulsating or
spinning variables, far below the third (95 stars) the hunch needed, and a matched control of 285 ordinary bright stars
shows 12 (4.2%, 2.4-7.2%), a difference well inside chance. So the shortfall of transits seen in TTS-0166 (2 seen where
about 68 were expected) is not explained by these stars being known pulsators or rotators. No candidate, no change to any test.**

## The idea in plain words
TTS-0166 looked at 286 bright stars for which Gaia's new data release lists a short back-and-forth speed swing, as if
an unseen companion were pulling on the star. If every one were a Jupiter-sized companion, about 68 should also cross
in front of the star and dim it; TESS saw 2. One explanation is that pulsating stars (which swell and shrink) or spotted,
fast-spinning stars can fake a speed swing, so many of these "orbits" are not companions at all. This run checks the
simplest version of that idea: how many of the 286 stars are already catalogued as pulsators or spinners, compared with
ordinary stars of the same brightness and temperature.

## What was done
1. **Sample.** The 286 stars of TTS-0166 that were searched (`data/sample286.csv`, column `measured`; 14 had no light curve there).
2. **Control.** 285 stars of the TESS Input Catalog, dwarfs (log g 3.8-4.7), each drawn at random to match one sample
   star within 0.25 in TESS magnitude and 400 K in temperature (800 K for a few), none of them on the Gaia speed-only list
   (scripts/ctl2.py, `data/control.csv`; seed 166; one sample star found no match, 285 of 286). Mean magnitude 8.80 vs 8.86, mean temperature 6820 vs 6842 K.
3. **Look-ups, same for both groups** (scripts/batch.py, scripts/analyse.py): the AAVSO Variable Star Index (VSX, HEASARC copy)
   within 10 arcseconds, and Gaia DR3's variability classifier (ESA archive, within 6 arcseconds, brightest match).
   Look-ups were sent in batches of 25 positions, because one-star look-ups took about 20 seconds each. VSX came from the
   HEASARC copy only; the Strasbourg (CDS) copy refused connections.
4. **What counts as a pulsator or rotator** (written before looking at the control): a VSX type that is one of DSCT, GDOR,
   SXPHE, BCEP, SPB, CEP, RR types, ACV, ROT, BY, RS, SR or LPV, or a Gaia class containing DSCT, GDOR, SXPHE, ROT, SOLAR_LIKE,
   RS, BCEP, SPB, CEP, RR or LPV. Eclipsing types are counted separately.

## Result (`data/numbers.json`, `data/classes.csv`)
| | Speed-only orbit stars | Matched control |
|---|---|---|
| Stars | 286 | 285 |
| Listed pulsator or rotator (VSX or Gaia) | 18 (6.3%, 95% 4.0-9.7%) | 12 (4.2%, 2.4-7.2%) |
| ... in VSX only | 17 | 11 |
| ... in Gaia's classifier only | 15 | 10 |
| Listed as eclipsing | 0 (under 1.3%) | 3 (1.1%, 0.4-3.0%) |
| Listed as any kind of variable | 36 (12.6%, 9.2-16.9%) | 24 (8.4%, 5.7-12.2%) |

The hunch needed at least a third (about 95 stars) listed AND a clearly lower control. The first part failed by a wide margin
(18 of 286), and the two groups' ranges overlap. Of the 18, 10 are spinners (VSX ROT or Gaia SOLAR_LIKE), 6 are
delta Scuti or gamma Doradus pulsators, one is a slowly pulsating B star and one an RS CVn star.

## What this does not say
Being unlisted is not proof of being steady: VSX and Gaia's classifier list only variability someone has already noticed,
and bright stars are well watched, so this is a floor, not a count. A star can also fake a speed swing without being
variable in brightness (an unseen star in a wide pair seen face-on, for example). The test shows only that the "known
pulsators and spinners" explanation does not account for most of the missing transits. The 2 sample stars with no Gaia match
within 6 arcseconds were counted as not listed in Gaia.

## Hunch follow-up
H-0166 (from TTS-0166): **did not hold up.** 18 of 286 stars are listed pulsators or rotators (6.3%, 95% range 4.0-9.7%;
`data/numbers.json`, `listed_pr`), against the one-third (95 stars) the hunch required, and the matched control has 12 of 285
(4.2%, 2.4-7.2%), overlapping ranges.

## Hunch
none this run.

## Suggested test improvements
none. (This run measured a catalogue share, not a gate; nothing in any test is implicated.)

## Sources and files
VSX via HEASARC (`aavsovsx`, fetched 5 Dec 2026 about 09:50 UTC); Gaia DR3 `gaia_source` and `vari_classifier_result` via the
ESA archive (same time); TIC via MAST (the control pool, same time). No archive was down for the sources used; the CDS (Strasbourg)
VizieR copy of VSX refused connections and was not needed. Data: `data/`. Code: `scripts/`.
