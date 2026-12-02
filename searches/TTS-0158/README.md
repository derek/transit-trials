# TTS-0158: Does Gaia's new brown dwarf around HD 78082 pass in front of its star?

**Result: no transit.** TESS shows no dip from the companion that Gaia DR4 sees tugging on HD 78082
(TIC 401789773, Gaia DR4 5324213984677157760). If it does cross the star, TESS would have caught one crossing in
about 80% of the timings Gaia allows, and fake dips of the expected size planted in the same light curves were
found 21-24 times out of 25. So the chance that it transits drops from about 7% (Gaia's orbit alone) to about 2%.
It stays a Gaia wobble companion with no transit; nothing here changes its status, and there is no case.

## In plain words

- **What:** Gaia's fourth data release (2 December 2026) measured tiny back-and-forth wobbles of stars caused by
  unseen companions. For HD 78082, a bright (G = 9.4) Sun-like star about 380 light-years away (parallax
  8.58 mas), the wobble says a companion of about 19 Jupiter masses (16.8-21.7, a brown
  dwarf, heavier than a planet but too light to shine like a star) circles it every 167 days.
- **Why this star:** a wobble gives the orbit's tilt. This orbit is tilted 94 ± 6 degrees, so close to edge-on that
  the companion might pass in front of the star (a transit). A transit would give the companion's size, which is
  almost never known for brown dwarfs found by wobble. Of 191 low-mass, well-measured DR4 wobble orbits we scored,
  this was the best bet: the highest chance of a transit that TESS could actually have caught, on a star that looks
  single (it sits on the normal star sequence, RUWE 1.02, Gaia's speed measurements show no big swing) and whose
  companion is not a known planet. Most other nearly edge-on "brown dwarfs" turned out to be pairs of ordinary
  stars (too bright for one star, or speed swings of 20-80 km/s). TESS watched HD 78082 in 8 sectors (2019, 2021,
  2023, 2025), about 216 days in all, longer than one orbit.
- **How:** we predicted from Gaia's orbit when a crossing could happen, how long it would last (about 10.7 hours)
  and how deep it would be (about 0.7% for a Jupiter-sized brown dwarf; 0.45-1.0% for sizes 0.8-1.2 Jupiter radii),
  then searched every TESS sector with two methods, ran each method on the light curve turned upside down to set
  the bar, and planted fake dips to measure what we would catch.

## Novelty checks (before searching)

- Gaia DR3 had no orbit for this star (checked against our DR3 orbit list); the companion is new in DR4. The Gaia
  team lists it on its own DR4 exoplanet/brown-dwarf candidate list as Gaia-ASOI-04369 (origin "ExoProba"), so
  the wobble itself is the Gaia team's find, not ours.
- Not a TOI or CTOI (ExoFOP lists fetched 2026-12-02 07:32 / 07:31 UTC), no SPOC TCE, no TESS-SPOC full-frame
  detection report (MAST, 2026-12-02 22:19 UTC). No NASA Exoplanet Archive entry within 10".
- Not in the November DR3 wobble search (512 stars with TESS-SPOC light curves) or in TTS-0155 (QLP-only stars).
- Literature look-up (`data/literature_lookup.json`, 2026-12-02 22:16 UTC; 31 of 32 look-ups answered, the VizieR
  all-catalogue cone failed): SIMBAD names it HD 78082 (CD-50 3803); the 5 papers are catalogues (Henry Draper,
  stellar-diameter lists). Nothing on a companion. No VSX entry. "Nothing found" is not proof of anything.

## The orbit and the prediction

Gaia gives two solutions for this star (a Campbell-element "Orbital" one and a Thiele-Innes "OrbitalAlternative"
one); both are used and agree (`numbers.json`):

| | Orbital | OrbitalAlternative |
| --- | --- | --- |
| Period | 167.13 ± 0.98 d | 167.15 ± 0.96 d |
| Tilt | 94.0 ± 6.1° | 93.8 ± 5.9° |
| Eccentricity | 0.19 ± 0.21 | 0.19 ± 0.23 |
| Companion mass | 19.2 MJ (16.8-21.7) | 19.2 MJ (16.9-21.6) |
| Chance of a transit (conjunction A / B) | 5.6% / 7.7% | 6.6% / 8.8% |
| If it transits, TESS saw one (SPOC only / with QLP 89-90) | 65% / 78-83% | 67% / 79-84% |

Host mass 1.15 Msun and radius 1.14 Rsun from Gaia DR4 FLAME. Astrometry cannot say on which side of the sky the
companion is, so there are two possible crossing times per orbit (A and B); only one is real.

**Timing windows are wide.** Drawing each of Gaia's orbit numbers separately (the method frozen for Searches 5-6,
`discovery-gaia-dr4/scripts/wobble_transits.py`), the 95% window for a crossing is 177-276 days wide, longer than
the orbit, because the time of closest approach is uncertain by ±27-32 days. So Gaia fixes how likely and how long
a crossing is, but not when; the search therefore covers every TESS sector, and the coverage numbers above are the
share of Gaia-allowed timings that land on TESS data. Under the frozen Search 6 rule (windows wider than 30 days are
dropped) this star is *unmeasured*, and the verdicts table says so (`bd.transit_window`).

## What we found in TESS

**The star spins fast and is spotted.** The light curve rises and falls by 0.3-1.5% every 1.9 days, with a
harmonic at 0.95 days, in every sector from 2019 to 2025 (strongest in sector 9; same in the 2-minute data, so it
is the star itself). That is starspots on a star rotating in 1.9 days, which points to a young star. This
flicker is as large as the dip we want, so it has to be handled first.

**Method 1: remove the flicker, then the toolkit's single-dip search.** We fitted the flicker in each sector as a
sum of up to 15 sine waves, skipping any stretch that sits low so a real dip is not fitted away (a first version
without that rule erased planted dips: only 5 of 40 found), then ran DIPLO 0.4.0's single-dip box search
(`transit.single.search`) on the real and upside-down light curves.
- SPOC sectors: upside-down maximum SES 8.5. Five real events beat it (S62 t = 3007.43, 2994.53, 3013.74; S36
  2305.38; S63 3024.71). Each sits where the sine model, unconstrained inside a skipped stretch, overshoots a
  brightness peak; the raw light curve there is smooth flicker with no sharp drop or rise
  (`figures/spoc_events.png`). Method 2 sees none of them except 2994.53, which it also flags and which is a
  starspot trough (below).
- QLP sectors 89-90: one event beats the upside-down maximum (8.2): t = 3733.40 (2025 March), SES 19.0, 0.08%
  deep, 11 h. It starts at a data gap where the pointing jumps, is a slow ramp then a step, and is a tenth of the
  expected depth: an artefact of QLP's detrending at the gap edge (`figures/s89_zoom.png`).
- Planted dips (0.7%, 10.7 h, ~1 h ingress) found: SPOC 37/40 (80-97%), QLP 40/40 (91-100%).

**Method 2: look for the two sharp edges a transit must have.** A brown dwarf crossing a 1.14 Rsun star dims it in
about an hour; the flicker changes the light by at most about 0.1% per hour. So we searched the plain light curve
(no flicker model) for a drop and a matching rise 8-14 hours apart, real and upside down.
- SPOC: upside-down maximum 0.23% on both edges. Eight real events clear it (`data/edges_full_list.json`). Seven
  are in sector 9 and repeat every 1.9 days: they are the deepest spin troughs (`figures/s9_2min.png`); a 167-day
  orbit gives one dip per sector pair, not seven in fourteen days. The eighth (S62, t = 2995.06, 0.234% against the
  0.228% bar) is the same stretch as method 1's 2994.53 event and is a spin trough too: the flux falls 1.5% over
  half a day into the trough at 2995.1, two days after the previous trough at 2993.1 (`figures/spoc_events.png`).
- QLP 89-90: no upside-down event; the one real event is the same gap artefact (0.06% edges).
- Planted dips found: 0.45% deep 21/25 (65-94%) SPOC and 22/25 (70-96%) QLP; 0.7% deep 24/25 (80-99%) in both.

**Vetting tests.** No dip survived, so there was nothing to send to the pixel, fit, LEO-Vetter or TRICERATOPS
tests. Every event above a bar was ruled out by looking at it (spin trough, model overshoot, data-gap artefact);
the reasons are in the verdicts table rows.

**What it means.** Combining Gaia's ~7% chance of a crossing with TESS seeing ~80% of possible timings and catching
~85-95% of such dips, the chance that this companion transits falls to about 2%. TESS's own future visits to this
part of the sky (it is observed in pairs of sectors about every two years) could close most of the rest.

## Comparisons, misses included

- Method 1 vs method 2 on the same planted 0.7% dips: 37/40 vs 24/25 on SPOC, 40/40 vs 24/25 on QLP; the two
  agree within their 95% ranges. On real data they disagree on which events stand out (method 1: S36/62/63
  overshoots; method 2: S9 spin troughs); neither shows a transit-shaped dip.
- The first version of method 1 (no skipping of low stretches) found only 5/40 planted dips (median recovered
  depth 0.25% of 0.7%); it is kept in the scripts history for the record and not used.

## Files

- `scripts/`: `pick.py`, `side.py`, `score.py` (choosing the star from the DR4 orbit table), `predict.py`,
  `coverage.py` (timing and coverage), `hunt.py` (first plain search), `prewhiten.py`, `planted.py` (method 1),
  `edges.py` (method 2), `verdicts_rows.py`.
- `data/shortlist_191_orbits.csv`: the 191 scored orbits; `coverage.json`, `hunt_final.json`, `edges.json`,
  `planted.json`, `edges_full_list.json`: raw outputs; `numbers.json`: every number quoted here, recomputed from those files.
- `data/literature_lookup.json`: literature look-up output.
- To regenerate: the DR4 orbit table is `discovery-gaia-dr4/wobble/dr4_run/scored.csv` in the project folder
  (built from the DR4 bulk Parquet files by `dayone/bulk_orbits.py`); side tables come from the DR4 bulk files via
  `dayone/bulk_dr4.py`; TESS light curves via `lccache` (TESS-SPOC, QLP). Scripts expect a working folder with
  those inputs (they were run from `/home/user/work`).

## Suggested test improvements

1. **Use Gaia's correlation table for transit timing.** The frozen window method draws each orbit number on its
   own, which makes windows longer than the orbit here (177-276 d). The DR4 orbit rows carry a full correlation
   vector (66 or 136 values), but its parameter order is not documented in the bulk files; once it is (or with our
   own refit of the epoch astrometry), windows should shrink and Search 6's 30-day rule would stop marking such
   stars unmeasured. This is the second time loose timing has limited a wobble transit check (the November DR3
   search found median coverage of 15% for the same reason), so it qualifies as a recurring weakness.
2. **Spotted stars need a flicker step that cannot erase dips.** The toolkit's 2-day running median leaves a
   0.2-0.6% 11-hour scatter on this star, so a 0.7% brown-dwarf dip would score SES 1-3 and be missed. A sine
   model that skips low stretches recovers dips (37/40) but invents dips where it overshoots; the two-edge test
   avoids both. Worth testing on the scorecard before any use; one star is not a basis for a change.
