# TTS-0166: Gaia DR4 light speed-only companions, TESS dips at the Gaia period (Gaia B15c)

**Result: no new candidate. Of 286 bright stars searched, 4 showed dips at Gaia's period: one is a published brown dwarf
(TOI 569), one is an already catalogued eclipsing star, one is a pulsating star whose wave shows up upside down too, and
one is 57 sigma away from Gaia's period. The fake-companion test found 86% of planted dips, yet only 2 real transiting
companions turned up where about 68 were expected if every Gaia orbit were a real Jupiter-sized companion: so most of
these short speed-only orbits on bright stars either do not transit or are not companions.** Of the 28,903 stars on the
list, only 23% (6,717) could be matched to the TESS catalogue in the time available: the rest are unmeasured.

## The idea in plain words
Gaia measures how fast stars move toward and away from us. When that speed swings back and forth every few days,
something unseen is pulling on the star. If the unseen thing also crosses in front of the star, TESS sees a small dip
at exactly the same period, and the depth gives its size: a planet or brown dwarf is small, a faint star is bigger.
This run takes Gaia DR4's wider list (speed-only orbits of 0.5-30 days whose companion would weigh under about 80
Jupiter masses; built in TTS-0162) and looks for dips at Gaia's period. TTS-0161 saw no new dips where 3-4 were
expected. This run tests that hunch on many more stars.

## What was done
1. **Sample.** 28,903 DR4 stars (TTS-0162, `data/`). Speed-only orbit rows carry no sky position, so each star was
   matched to the TESS Input Catalog by its Gaia id at MAST (scripts/tic_ids.py, 100 ids per query, random order,
   ~15 minutes, MAST answered slowly but without errors). **6,717 stars (23.2%) were matched; the other 22,186 are
   unmeasured** (MAST throughput, not a refusal; they are queued). No other copy of the TIC by Gaia id was
   reachable at the time (the CDS mirrors failed on 3 Dec; the Harvard VizieR mirror only answers one-star cones).
2. **Slice.** From the matched stars: host mass from the TIC gives a minimum companion mass under 80 Jupiter
   masses, dwarf stars (log g 3.8 or higher), TESS magnitude 11 or brighter: 998 stars. The brightest 300 (T 4.96-9.69)
   were searched (scripts/b01_select.py). 14 have no TESS-SPOC light curve: unmeasured. **286 searched.**
3. **Search.** DIPLO 0.5.0 periodic search, 0.5-62 d, real and upside-down light curves with identical settings, scoring
   cut from the frozen `periodic_gates_v8` (coherent 14.86, semi 12.0). A peak counts as a match if it sits within
   max(3 sigma, 1%) of Gaia's period, half or double it (the rule of TTS-0161; this rule was set before looking at
   these results).
4. **Chance level.** 20 decoy periods per star (log-uniform 0.9-40 d, away from simple ratios of Gaia's period): 36 of
   5,720 windows matched on real light curves (0.6%) and 21 of 5,720 on upside-down ones (0.4%).
5. **Cheap checks on all 300** (scripts/s04_cat.py): TOI/CTOI/SPOC TCE lists (known.for_star), TESS eclipsing-binary
   catalogue, VSX within 120". NASA's TESS-SPOC full-frame report was checked for the three eclipse leads only.
6. **Fakes.** One limb-darkened Jupiter-size transit planted per star at Gaia's period, random phase and impact
   parameter, same search and rule (scripts/s08_inject.py): found **247 of 286 (86%, 95% range 82-90%)**.
7. **Gaia-eclipse leads** (from TTS-0162, scripts/eb3.py, s3b.py, fold.py): TIC by position, known lists, SPOC search
   at Gaia's period.

## Results
Stars matching Gaia's period: **4 of 286 real (1.4%, 95% range 0.5-3.5%) and 4 of 286 upside-down**, so no excess
over the control.

| TIC | Gaia P (d) | What | Reading |
| --- | --- | --- | --- |
| 123482865 | 6.5565 | dip 0.22%, score 82 | **TOI 569.01**, a published transiting brown dwarf: our search re-found it (positive control) |
| 30540538 | 1.5999 | dip 0.25% at 2x Gaia P, score 25 | already in the TESS eclipsing-binary catalogue, 9 SPOC TCEs at 1.5998 d, Ap star: a known system |
| 188735313 | 4.0093 | wave at P and P/2 | delta Scuti / gamma Dor pulsator; as strong upside down (83 vs 98): not a dip |
| 211414372 | 3.2364 | dip 0.22%, 1.3 h at 1.6274 d | 57 sigma from half of Gaia's period, only matched by the 1% tolerance; too short for this 2.6 solar-radius star: unconfirmed signal, ignored |

No star passed as new, so **no TRICERATOPS run was needed**, and no literature look-up case was opened.

**The hunch.** If each of the 286 stars had a Jupiter-size companion on Gaia's orbit, the geometry predicts
about 80 transiting (sum of transit odds), of which about 68 should be found at the 86% recovery. We found 2 real ones
(TOI 569, the catalogued eclipsing star). Reading: most of these short speed-only orbits on bright (T under 9.7) stars
either do not line up for a transit by a wide margin or are not companions at all (pulsators, spotted or fast rotating
stars mimic speed swings; the sample is dominated by A and F stars). This is a statement about Gaia's list, not
about our tests, which found 86% of planted dips. How sure: **likely**; the transit-odds sum assumes a Jupiter-size
companion on a circular orbit and is crude.

### Gaia-eclipse leads (3 stars where Gaia also saw eclipses at the orbit period)
| Gaia DR4 id | TIC | Host (TIC) | Min. companion mass | Known lists | TESS at Gaia's period |
| --- | --- | --- | --- | --- | --- |
| 2951130032622172544 | 287846583 | 11,100 K, 4.2 R_sun, 2.9 M_sun | 125 MJ | none (no TOI, TCE, FFI report) | **dips 17.5% deep**, odd and even equal, no secondary (SPOC sector 6 only, scatter 3.8%) |
| 5817287603328976512 | 303558359 | 7,040 K, 3.0 R_sun, 1.55 M_sun | 101 MJ | none | no dip near Gaia's period (best peaks score about 5) |
| 6138145639130739584 | 30495035 | 7,320 K, 3.0 R_sun, 1.66 M_sun | 96 MJ | none | no dip near Gaia's period (best peaks score about 5.5) |

The three minimum masses are 96-125 Jupiter masses: **small stars, not planets or brown dwarfs**. For TIC 287846583
the 17.5% dips at the Gaia period are far too deep for a 0.1 solar-mass companion crossing a 4.2 solar-radius star
(about 0.1% expected), so the eclipses are probably a different or bigger pair in the same pixel or a hierarchical
triple: **unexplained lead, Unconfirmed signal, not a candidate**; it needs the pixel test and a second sector. For the
other two the expected eclipse depth (about 0.1%) is below what these data can show: *no dip found, not a rule-out*.
(Gaia's DR3 table was not used; the star ids differ between DR2 and DR4 only in the TIC's GAIA column, which is DR2.)

## Novelty
Nothing is claimed. TOI 569 is published; the rest are known or not at Gaia's period.

## Unmeasured
22,186 of 28,903 stars with no TIC match yet (MAST speed, about 3 batches of 100 per minute); 14 matched stars with no
TESS-SPOC light curve; 698 matched eligible stars fainter than the 300 searched; TESScut/QLP not tried.

## Suggested test improvements
none. The fake test found 86% (82-90%), upside-down matches equal real ones, and the shortfall of real transits looks like
a property of Gaia's list, not of our tests.

## Files
`scripts/` (tic_ids.py match, b01_select.py slice, s03 search, s04 catalogues, s05 match rule and decoys, s08 fakes,
s09/s10 classes and verdict rows; eb3.py, s3b.py, fold.py for the leads), `data/` (sample, catalogue checks, matches,
numbers.json, per-star search peaks, TIC parts, `not_yet_searched.csv.gz` for the next slice). Bulk light curves stay on
local disk (lccache). Model and toolkit version: `provenance.json`.
