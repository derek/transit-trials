# TTS-0208: TESS check of the last eighteen Gaia transit candidates that are on no NASA list (ledger line B28p)

**Result: no planet candidate. 7 of the 18 stars dip at Gaia's period in TESS (95% range 20-61%), and all 7 turn out to be
giant-sized (about 10 to 15 Earth radii) or pair-like.** One of them, TIC 332506555 (Gaia-TROI-01100, 1.9579 days), first
looked small (about 1,100 ppm, 3.4 Earth radii) and passed every cheap test plus the density, pixel and LEO-Vetter tests. A
check of the light curve's aperture then showed that the dip had been diluted: measured on the target's own pixel it is about
1.5% deep, close to Gaia's own 2.5%, which makes the body giant-sized. So it is a giant-sized lead, never a pass. This slice
finishes the list of 160; the hunch that the dips among these stars are mostly eclipsing star pairs (H-0194) **did not hold up**.

## The idea in plain words
Gaia's space telescope lists 1,007 stars it thinks dim like a planet crossing the star (`vari_planetary_transit`); 468 are on
no TOI, CTOI or NASA list. The scouting thread (`ops/astrobot/dr4_scout/`) screened them with a crude rule written once and
not tuned (the "clean" filter in its README), which leaves 160. This run takes the last 18 of that list sorted by brightness
(rows 143-160, Gaia G 14.43 to 14.85, `data/rows143_160.csv`; `scripts/s00_rows.py` rebuilds the list and checks that rows
127-142 match TTS-0207 exactly). None had been checked before (`data/shortlist.csv`).

## What was done (`scripts/`, `data/`)
Scripts are copies of TTS-0207's, DIPLO 0.8.0 (the pinned version) and its frozen tests, unchanged (`periodic_gates_v10`
cheap tests, `periodic_gates_v8` mask for the search, `deep_tests_v9` expensive tests).
1. TIC match by position (15 arcsec, Gaia G within 0.5 mag): 18 of 18 matched (`data/sample.csv`), TIC 8.2 from VizieR's
   Harvard copy (`IV/39/tic82`), the same release MAST serves. All 18 were observed by TESS (4 to 21 sectors).
2. **Light curves.** None of the 18 has an MIT QLP or TESS-SPOC light curve (TESS magnitude 13.9-14.3, fainter than those
   pipelines' usual limit), so all come from **full-frame image cutouts from MAST TESScut** (15x15 pixels, the last 4 sectors
   each), with a simple 3x3-pixel aperture (`scripts/s01a_sectors.py`, `scripts/s01b_tesscut.py`; not corrected for
   crowding). The curves are kept outside the repository in the project folder
   (`hourly-searches/outputs/TTS-0208/tesscut_lc/`); the two scripts with `data/tesscut_sectors.json` remake them.
3. DIPLO periodic search, 0.4-15 d, **real and upside down**, plus **one planted fake** per star (2,000 ppm, 2.5 h, 3.3 d)
   (`data/search.jsonl`).
4. A direct fold at Gaia's period and at 1/3, 1/2, 2/3, 3/2, 2 and 3 times it, with Gaia's duration, real and upside down
   (`data/fold.csv`, summary `data/numbers.json`). The rule for "dips at Gaia's period", unchanged since TTS-0198: fold
   signal-to-noise at least 7 and more than twice the upside-down fold.
5. For the 7 stars that dip: DIPLO's cheap tests (`data/gates_v10.json`, `logs/s05.log`), a hand odd/even and half-cycle check
   (`logs/s07.log`), NASA's and other published lists (`transit.known`, and NASA's TESS-SPOC full-frame detection reports
   read at MAST: none exists for any of them), the TESS Ten Thousand and SuperWASP eclipsing-pair lists and VSX
   (`data/lists.json`, VizieR Harvard copy), and the literature look-up (`literature/TIC*/`).
6. For the one star that passed every cheap test (TIC 332506555): DIPLO's expensive tests (`data/deep_332506555.jsonl`,
   `logs/s11_332506555.log`), then two new measuring-only checks of the light curve's aperture (`scripts/s12_aperture.py`,
   `scripts/s12b_neighbour.py`, below).
Verdicts rows: run `gaia-dr4-troi-unlisted-rows143-160` in the shared verdicts table (`scripts/s08_verdicts.py`).

## What we found (`data/numbers.json`, `data/fold.csv`, `logs/s05.log`, `logs/s07.log`)
| Gaia candidate (TIC) | Gaia period | Fold at Gaia period, real / upside down (S/N) | Planted fake found | Outcome |
| --- | --- | --- | --- | --- |
| 01026 (250509965) | 0.577 d | 0.4 / 1.8 | yes | no dip |
| 01295 (91033313) | 3.018 d | **32.0 / 3.2** | no | ~1.25%, fails only size (14.3 Earth radii): giant-sized lead |
| 01291 (365652723) | 9.161 d | 2.1 / 5.4 | no | no dip (search's top peak 7.46 d is not a simple ratio of Gaia's) |
| 00935 (240616468) | 1.966 d | 0.1 / 0.1 | no | no dip |
| 00914 (236206485) | 1.448 d | 2.3 / 2.5 | no | no dip |
| 01253 (390006168) | 4.775 d | 3.4 / 3.7 | no | no dip |
| 01156 (293809890) | 2.113 d | **24.2 / 3.3** | no | ~1.0%, fails only size (14.7 Earth radii): giant-sized lead |
| **01100 (332506555)** | 1.958 d | **17.4 / 4.9** | yes | passes every cheap test on a diluted light curve; undiluted dip is giant-sized (below) |
| 01168 (30043510) | 3.459 d | 1.5 / 1.6 | no | no dip |
| 01145 (152368325) | 2.770 d | **38.1 / 4.2** | no | ~1.35%, fails size (13.0 Earth radii): giant-sized lead |
| 00973 (365821651) | 0.528 d | 0.0 / 0.0 | no | no dip |
| 01095 (39465912) | 6.877 d | **12.0 / 3.1** | no | odd and even dips differ (6,720 vs 4,050 ppm, 3.2 sigma): pair-like; size 10.6 |
| 00912 (367168585) | 1.303 d | **9.4 / 3.0** | no | ~0.85%, fails only size (11.8 Earth radii): giant-sized lead |
| 01108 (21618684) | 1.629 d | 1.6 / 2.9 | no | no dip |
| 01040 (14662651) | 3.007 d | 0.0 / 0.0 | no | no dip |
| 00966 (298554059) | 3.129 d | 2.0 / 0.5 | no | no dip |
| 00960 (28638278) | 1.822 d | **27.7 / 2.1** | no | ~1.0%, fails only size (10.4 Earth radii): giant-sized lead |
| 01175 (97922358) | 4.699 d | 4.9 / 2.6 | yes | no dip |

- **TIC 332506555 (Gaia-TROI-01100), 1.95788 days: giant-sized lead.** In the search light curve the dip is about 1,100-1,200
  ppm (odd 1,030 +- 85, even 1,190 +- 85 ppm, 1.4 sigma apart; no dip half a cycle later, 2 +- 61 ppm; 54 dips). DIPLO finds
  the period on its own (SDE 75.6 against Gaia's 1.95794 d), every frozen v10 cheap test passes (size 3.4 Earth radii on a 0.81
  solar-radius, 5,100 K star), and the expensive tests that ran pass too: the dip's shape fits the star's density, DIPLO's
  pixel test names the target as the best source (8 sectors), LEO-Vetter passes, and the dip is seen again in both halves of
  the data. Gaia shows no companion (RUWE 0.99, no orbit, no eclipsing neighbour within 2 arcmin). On no NASA list, no VSX
  entry, no paper (`literature/TIC332506555/`, SIMBAD not reached).
  **But Gaia's dip is 27 mmag (about 2.5%), some 23 times the TESS depth**, while the other six dipping stars agree with Gaia
  within 1.0 to 1.9 times. A star 7 times brighter (TIC 332506552, T 11.8) sits 41 arcseconds away, two TESS pixels. Two
  measuring-only checks:
  - `scripts/s12b_neighbour.py` (`data/neighbour_332506555.json`): a 1-pixel aperture placed on the target by the image's
    sky coordinates shows a **15,000 ppm dip at 21 sigma**; the same on the bright neighbour shows nothing (0.07 +- 0.23 e/s,
    0.3 sigma). A 3x3 aperture on the target gives 7,200 ppm. So the dip is on the target and the search's aperture, which
    is centred on the brightest of the middle 3x3 pixels, sat off the target toward the neighbour and diluted the dip about
    tenfold.
  - `scripts/s12_aperture.py` (`data/aperture_332506555.json`) on the search's own aperture centre: depth rises from 1,210 to
    2,090 ppm going from 3x3 to 5x5, the opposite of the control star TIC 28638278 (11,980 to 6,600 ppm), which also says the
    search's centre is not on the dimming star.
  With a 1.5-2.5% dip on a 0.81-0.83 solar-radius star the body is about 11-15 Earth radii, past the 8 Earth-radius size
  rule, so **giant-sized: a lead, never a pass** (when in doubt, downgrade). TRICERATOPS was started and then stopped before a
  result, because a false-alarm number for the diluted 1,100 ppm dip would not answer the question; it is *not measured*.
- **Six more stars dip at Gaia's period** and all are giant-sized (10.4-14.7 Earth radii) or pair-like: TIC 28638278,
  91033313, 152368325, 293809890 and 367168585 fail only the size rule; TIC 39465912's odd and even dips differ by 3.2 sigma,
  as in an eclipsing pair seen at twice the period. None is on the TOI, CTOI or TCE lists, the TESS Ten Thousand or SuperWASP
  pair lists, or VSX (`data/lists.json`). TIC 152368325 is named in the Gaia DR4 transit-candidate paper (Binnenfeld et al.
  2026, arXiv:2612.03385, found by the literature look-up), so Gaia's team lists it too; TIC 91033313's two full-text hits
  are unrelated papers that contain the same digits.
- **Planted fakes:** found in 3 of 18 stars (17%, 95% range 6-39%). So "no dip" on the quiet stars is a weak negative.
- **Counts for lead H-0194.** 7 of 18 measured stars dip at Gaia's period (39%, 95% range 20-61%). With the running count (29
  of 123 after TTS-0207) that is **36 of 141 measured unlisted stars** (26%, 95% range 19-33%) over the whole list of 160.

## Hunch follow-up
**H-0194** (from TTS-0194: "pairs, not planets, may be what dips among the unlisted ones") **did not hold up.** Its test was to
continue down the clean list and give every star that dips the odd/even and half-cycle check; it would hold up if more than
half of the dipping stars showed an odd/even or half-cycle difference over 3 sigma, with at least 4 such stars. Over the nine
slices that ran that check (TTS-0194, 0198, 0200, 0201, 0203, 0204, 0205, 0207 and this one: their `logs/s07.log`, and
TTS-0194's README for its one star), **4 of 38 checked stars (11%, 95% range 4-24%)** show such a difference: TIC 110107016
(odd/even 6.7 sigma), 131498839 (half-cycle 25 sigma), 203009377 (half-cycle 8.5 sigma, a star whose brightness varies) and
39465912 (odd/even 3.2 sigma). Far short of half. In this slice, 6 of the 7 dipping stars are giant-sized instead (one of them
also pair-like). Each slice used its own dip rule
(TTS-0198 onward: fold signal-to-noise at least 7 and twice the upside-down fold), not exactly the lead's "above 8, upside down
under 5"; with the lead's rule the checked set changes by a few stars, not enough to reach half.

## Hunch
A hunch, not a finding: some of the small dips found in our own cutout photometry may be diluted giant-sized dips, like
TIC 332506555 here. Its search aperture missed the target by enough to make a 1.5% dip look like 0.1% (`data/neighbour_332506555.json`),
and the earlier cutout-only signals that looked small and passed every cheap test (TIC 331695337 in TTS-0207, TIC 373806689,
120592592 and 121931822 in TTS-0205, 1,500 to 2,400 ppm) were measured the same way. Placing a 1-pixel aperture on each target
by its sky position (`scripts/s12b_neighbour.py`) would show it: if the dip there is several times deeper than in the search
light curve, the body is bigger than the cheap tests thought.

## Suggested test improvements
- **Cutout aperture placement (likely; this is a search-folder script, not a DIPLO test).** `s01b_tesscut.py`, copied since
  TTS-0205, centres its 3x3 aperture on the brightest of the middle 3x3 pixels, not on the target's sky position. For TIC
  332506555 that put the aperture off the target next to a 7x brighter star, and the size rule (G3) passed a dip that is about
  1.5% deep on the target (1,100 ppm in the search curve vs 15,000 ppm on the target pixel, 21 sigma; neighbour pixel 0.3
  sigma). 1 star of 1 checked here; the control star TIC 28638278 behaves normally. Fix: place the aperture with the cutout's
  WCS (as `s12b_neighbour.py` does). Cost: none to the upside-down run (the same aperture is used for both); it changes only
  how deep cutout dips look. It is not a gate change and would only have demoted a signal here.
- **Gaia-vs-TESS depth as a flag (hunch).** For the 7 dipping stars the Gaia depth is 1.0-1.9 times the TESS depth, except TIC
  332506555 at 23 times, which was the diluted one. A ratio far from 1 is a cheap warning sign for dilution or the wrong
  star; 1 case of 7, so a hunch only.

## Follow-up queued (ledger)
Re-measure the earlier small cutout-only signals with a target-centred aperture (hunch H-0208). The six giant-sized leads here
(TIC 28638278, 91033313, 152368325, 293809890, 367168585, 332506555) are giant-sized dips on faint stars; no follow-up queued
beyond the lead lists.

## Sources and files
Gaia lists from the scout thread (`ops/astrobot/dr4_scout/`, ESA TAP of 5 Dec 2026). TIC 8.2 from VizieR's Harvard copy
(`IV/39/tic82`); TESS sectors and full-frame cutouts from MAST TESScut through the shared cache; TOI, CTOI, TCE, T16 and NASA
archive lists from DIPLO's saved copies; NASA's TESS-SPOC full-frame reports from MAST (6 Dec, 14:47 UTC). Pair lists and VSX via
VizieR (Harvard copy). SIMBAD not reached (Harvard copy timed out, Strasbourg copy HTTP 404); the VizieR "all catalogues" cone for
TIC 332506555 broke off (unmeasured). During TRICERATOPS, ESA's Gaia archive answered HTTP 503 and DIPLO moved to its async
service. DIPLO 0.8.0 in a fresh virtual environment. The README draft came from the Platform credit writer (`tools/platform_llm.py`)
and was rewritten by hand against the raw files after the aperture check changed the result.
