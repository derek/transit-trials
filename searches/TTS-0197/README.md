# TTS-0197: Hunch test H-0172: does the upside-down check leave a mirror bump where the real dips are?

**Result: held up, as a lead only. In 6 of the 9 stars that could be tested, the upside-down match sits within 0.05 of an
orbit cycle of the real eclipses (67%, 95% range 35-88%); random phases would give about 1 of 9 (10%), and pairing each star's
real dips with a different star's upside-down match gave 8 of 72 (11%). It is not clear the bump is a physical echo: it
may be a side effect of how the light curve is flattened. No new candidate, no case opened.**

## The idea in plain words
Our searches run every light curve twice: right way up, and turned upside down. The upside-down run is the control: it
should find nothing, because a mirror image of a star has no real eclipses. In the Gaia "edge-on orbit" slices 2, 3 and 4
(TTS-0169, TTS-0170, TTS-0172) the control matched Gaia's orbit period in 13 stars, many more than chance (about 2 to 4
of 322 made-up decoy periods per slice). The hunch (written in TTS-0172) was that a real eclipse might leave a faint mirror
bump at the same place in the orbit. If so, the control's matches are not random noise but echoes of real eclipses.

## Test and rule (written before the run, ledger line H-0172)
For each star with both a real match and an upside-down match at Gaia's period (or half of it), take the highest-scoring
match of each, and compute the phase gap: (upside-down reference time minus real reference time) divided by the real
period, folded to -0.5..0.5 of a cycle. "Agree" means the gap is at most 0.05 of a cycle, a window 0.10 wide, so random
phases agree with chance 0.10 per star. Held up if more stars agree than random phases give, with binomial counts.

## What we found (`data/phase_gaps.csv`, `scripts/phase_test.py`)
- 13 stars have an upside-down match (TTS-0169: 5, TTS-0170: 5, TTS-0172: 3; `matches.csv` of each slice).
- 4 of the 13 have no real match at all (TIC 63071165, 291066340, 219074747, 311916000), so there is nothing to compare:
  **untestable**, not counted as agree or disagree.
- Of the 9 testable stars, **6 agree** (TIC 38571908, 97489285, 307361219, 198182313, 407661994, 229674420) with gaps of
  0.004 to 0.038 of a cycle. 3 do not: TIC 364301959 (gap -0.40) and TIC 140639374 (-0.39), both about the other half of
  the orbit, and TIC 233095433 (+0.10).
- Chance: 0.9 of 9 stars by random phase. Binomial chance of 6 or more of 9 at p = 0.10: 0.0001. 95% range for 6 of 9
  (Wilson): 35-88%.
- Other comparisons we computed (all of them, not only the favourable one): a tighter window of 0.02 gives 2 of 9 (chance
  0.4); a wider 0.10 gives 6 of 9 (chance 1.8). Pairing each star's real match with a different star's upside-down match
  (72 pairs, `phase_test.py` output) gave 8 agree (11.1%), as random phases predict.

## Why this is only a lead
The upside-down matches are weak (search score 12 to 25) next to the real ones (146 to 981). Three things could explain a
mirror bump near a very strong real dip, and this test cannot tell them apart: (1) the flattening step that removes slow
drifts can raise the light just beside a deep dip; (2) the bump may be that same dip's neighbouring noise; (3) a real
physical effect. The gaps are 0.004 to 0.038 of a cycle; the dips themselves last 0.004 to 0.047 of a cycle (for the 6
agreeing stars the gap is 0.2 to 5 dip lengths), so they sit on or just beside the dip, which fits (1) and (2) as well as (3).
The reference times in the match files are the search's own peak times; an earlier note (TTS-0152) found they do not always
fold onto the dips, so each gap carries a few hundredths of a cycle of slop. When in doubt this is not an echo claim.

## Not measured
No light curves were re-read in this run (analysis of saved search outputs only), so the flattening explanation was not
tested. No TRICERATOPS, nothing was run on the 4 untestable stars, and the stars from slices 1 and 5 and QLP re-runs were not
included (their match files differ in format or period).

## Sources used
Saved files of earlier searches in this repository (`searches/TTS-0169`, `TTS-0170`, `TTS-0172`, `data/matches.csv`). No
archive was contacted, so no outage rule applied. This README was written by the helper, not the Platform-credit draft,
checked against `data/phase_gaps.csv` and the script output.

## Hunch follow-up
H-0172 (from TTS-0172): **held up** (a lead, not a finding). 6 of 9 testable stars agree within 0.05 of a cycle (67%, 95%
range 35-88%) against 0.9 expected by chance (P of 6 or more = 0.0001; `data/phase_gaps.csv`). 4 more stars had an
upside-down match but no real match and could not be tested. A shuffled-pairing control gave 8 of 72 (11%).

## Hunch
The mirror bump sits right beside the dip (0.2 to 5 dip lengths away), so it may be a side effect of flattening the light
curve rather than a physical echo; if so, the upside-down control should lose these matches when the flattening window is
widened. A test would be to re-run the 6 agreeing stars with a wider flattening window and see whether the upside-down match
disappears while the real dip stays. This is a hunch, not a finding.

## Suggested test improvements
none from this run. (The mirror bump, if it is a flattening effect, would mean the upside-down control is slightly
stricter than a pure null for stars with very deep dips. That is a hunch on 6 stars; the cost to the null cutoffs is not
measured, so it is not a suggestion yet.)
