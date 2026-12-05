# TTS-0193: TESS look at Gaia's seven brightest "dark heavy partner" stars (ledger line B28f, hunch lead H-184010)

**Result: the hunch held up. All 7 stars look like ordinary variable or binary stars, and none is a lead for a dark heavy partner.**
Six of the seven are already in a variable-star catalogue at the same star and the same period (five as eclipsing pairs, one as a
spotted rotator). The seventh, TIC 194923900, is in none we checked, but its light curve has a large wave (about 7%) that is far
bigger than a dark partner should cause; it is an unlisted ordinary-looking variable, not a find. Nothing here is a candidate.
The measurement is weak for small waves and for the two long-period stars (see below).

## The idea in plain words
Gaia lists 6,222 stars whose brightness seems to rise and fall twice per orbit, as a star does when an unseen heavy partner
stretches it into a slight egg shape. If the partner gives off no light (a black hole or neutron star) that would be worth a look.
Most of these stars are ordinary pairs where the partner is just faint. The scouting thread guessed that the seven brightest,
cleanest ones (G under 13, RUWE under 1.4, Gaia's mass-ratio bound above 0.6) are ordinary binaries. We checked in TESS data.

## Rule written before any result (not changed afterwards)
Per star, at Gaia's period P: (a) a sine wave at 2/P (light-curve period P/2, what an egg-shaped star gives) or at 1/P counts as
"seen" if its amplitude beats the 99th percentile of 300 random frequencies on the same star (per-sector quadratic removed);
(b) eclipses: deepest narrow dip of the fold at P beats the 99th percentile of 300 random periods. A star is a **lead for a dark
heavy partner** only if (a) is seen at 2/P, (b) shows no eclipse, the star is in no eclipsing-pair or variable-star list at
that period, and the wave is not so large (over about 5%) that it looks like a close pair touching. HELD UP (the hunch) if at least 5 of the 7 stars are not
leads under this rule.

## What was done (`scripts/`, `data/`)
1. Matched each Gaia position to the TESS Input Catalog (MAST, 15 arcsec, Gaia G within 0.5 mag): 7 of 7 matched (`data/sample.csv`).
   Light curves via the cache: NASA 2-minute (SPOC) for 2 stars (TIC 263176817, 323455003), MIT QLP for 5.
2. Wave and eclipse tests (`scripts/s03_signal.py`, `data/signal.csv`).
3. **Eclipse test did not work, so it is not used.** In the first pass it also fired on the upside-down copy for the same 5 stars
   that have a big wave, so it cannot tell an eclipse from a smooth wave. A second try (`scripts/s04_prewhiten.py`, subtract six
   harmonics of Gaia's period, look for a dip left over) removes eclipses that repeat at that period too, so "no dip left" proves
   nothing (0 of 5 left; ignore). Eclipse status therefore comes only from the catalogues below.
4. Cross-match (`scripts/s05_catalogues.py`, `data/catalogues.csv`): TOI, CTOI, SPOC TCE, TESS eclipsing-binary catalogue, TESS Ten
   Thousand, SuperWASP, and the variable-star index VSX within 120 arcsec (VSX via VizieR mirror "Harvard").
5. Size check, information only (`scripts/s06_roche.py`, `data/roche.csv`): with the partner as heavy as Gaia's 3-sigma lower
   bound, does the TIC radius fit inside the visible star's Roche lobe (the largest size before it spills onto the partner)?
6. Sensitivity (`scripts/s07_inject.py`, `data/inject.csv`): a pure wave added at 2/P to each short-period star's own data.

## What we found (`data/numbers.json`, `data/summary.csv`)
| TIC | Gaia period | Light curve | Wave at 2/P (ppm) vs bar | Same star in a list, at Gaia's period |
| --- | --- | --- | --- | --- |
| 60210344 | 25.45 d | QLP, 6 sectors | 271 vs 558, not seen (**not measurable**: sector fit erases 25 d) | VSX rotator ASASSN-V J181345.88-344551.9, P 12.757 d (0.25% from half of Gaia's) |
| 1608312658 | 1.587 d | QLP, 2 sectors | 3,561 vs 4,994, not seen | VSX eclipsing OGLE-BLG-ECL-348129, P 1.587338 d |
| 194923900 | 1.017 d | QLP, 3 sectors | 71,215 vs 15,783, **seen** | none (nearest listed star 26 arcsec away, other period) |
| 59811229 | 0.4514 d | QLP, 5 sectors | 53,816 vs 2,467, seen (also 1/P) | VSX (Gaia DR3 class) eclipsing, P 0.451418 d |
| 244589224 | 0.544 d | QLP, 2 sectors | 76,027 vs 7,615, seen | VSX eclipsing OGLE-BLG-ECL-399536, P 0.543972 d |
| 263176817 | 42.75 d | SPOC, 10 sectors | 25,888 vs 29,202, not seen (**not measurable**, same reason) | VSX eclipsing ASAS J011243-8051.1 [EC], P 42.7 d |
| 323455003 | 0.9983 d | SPOC, 2 sectors | 85,214 vs 11,888, seen | VSX (Gaia DR3 class) eclipsing, P 0.99829 d |

- **Waves.** Four stars show a wave at 2/P of 5 to 9% (54,000 to 85,000 ppm), which is large. We did not compute the wave a dark partner would give; these
  amplitudes are the size seen in contact binaries (close pairs touching each other), and four stars are also eclipsing or
  rotating variables in lists. None is a lead. For 6 of 7 stars an outside list already has the star at the same period (6 of 7 = 86%, 95% range 49-97%).
- **The one unlisted star, TIC 194923900.** Large wave (7.1%), no list entry, and it overfills its Roche lobe even with the weakest
  partner mass Gaia allows (star radius 0.50 of the orbit size, lobe 0.39; the same holds for 3 other stars: 4 of the 4 stars that
  have a TIC mass and radius). The TIC radius may be inflated by a blended partner, so this is a rough note only. It is an
  unlisted variable that looks like an ordinary close pair; no dark-partner story needed.
- **How well this could see a small wave: poorly.** Only one short-period star has no big wave of its own (TIC 1608312658): a 1,000
  or 3,000 ppm wave was found in 0 of 10 tries, 10,000 ppm in 7 of 10 (bar 10,066 ppm). For the four big-wave stars the added wave
  is swamped by the real one, so that test says nothing about them. The two long-period stars (25 and 43 d) cannot be tested for
  waves with this method. So a small dark-partner wave in these stars would have been missed.
- **Not done:** Gaia radial-velocity scatter (asked for in the ledger line) was not measured, and the TESS pixel test was not run
  (no signal to pin down). The `literature.py` look-up was not run (no case was opened).
- **Verdict on the hunch: held up.** 7 of 7 stars are not leads (95% range 65-100%, so even this small sample leaves room for
  a rare real one among the other 6,215).

## Hunch follow-up
H-184010 (scouting thread's hunch that Gaia's brightest compact-companion stars are ordinary binaries): HELD UP. 7 of 7 stars are not leads for a
dark heavy partner (95% range 65-100%); 6 of 7 are already in variable-star lists at Gaia's period. Weak for small waves; two long-period stars untestable.

## Hunch
Hunch: TIC 194923900 (Gaia 4050000537741625472) is an ordinary contact binary that no variable-star list has yet. TEST: look it up
in the Gaia DR3 eclipsing-binary table and the ASAS-SN and ZTF variable catalogues (VizieR), and fold its TESS data at twice Gaia's
period (2.034 d) for unequal minima. HELD UP IF: a listed eclipsing class or two unequal minima appear at 1.017 or 2.034 d.

## Suggested test improvements
none. (The eclipse rule fired on upside-down copies of strongly variable stars; that is one run on 5 stars. If other hunts of big
variables show it, add a flip-control to the rule. Not recurring yet.)

## Sources and files
Gaia list from the scout thread (`ops/astrobot/dr4_scout/compact_companion_bright7.csv`); TIC via MAST; light curves via the shared cache
(NASA SPOC, MIT QLP, `data/signal.csv` source column); VSX via VizieR mirror "Harvard"; list versions in `data/catalogue_fetched.json`.
No archive was down, so no mirror switch was needed. DIPLO 0.5.0, frozen cutoffs untouched. No verdicts-table rows were written
(no transit signal tested). The write-up was drafted by hand, not by Haiku.
