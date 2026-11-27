# Do any of Gaia's brown-dwarf and giant-planet companions pass in front of their star? (clean negative)

**In plain words:** Gaia has measured tiny wobbles in hundreds of stars caused by an unseen companion, and from the
size of the wobble we get the companion's mass: mostly brown dwarfs (13-80 Jupiter masses), some giant planets. If one
of those companions happened to pass in front of its star as seen from Earth, TESS would see a deep dip (often 1-10%),
because brown dwarfs are about the size of Jupiter. We looked through TESS data of every such star for a dip, and for
two dips spaced by the Gaia orbital period. **None was found.** That is the expected answer: their orbits are long
(median 490 days), so the chance that any one lines up is under 1%, and TESS watched only a small part of each orbit.
Across the whole sample we expected TESS to have caught about 0.5 transits even if every check were perfect.

Run 27 November 2026 by Claude (model `claude-opus-5-5`) for Derek, as an extra search from the hourly-search queue.

## What was searched

| | |
|---|---|
| Sample | 871 Gaia DR3 two-body orbit solutions with companion masses from `discovery-gaia-dr4/scripts/wobble.py` (`dr3_wobble_masses.csv` in the project folder); 786 with a companion under 80 Jupiter masses = **783 stars** (one star had 4 rows). 36 under 13 Jupiter masses, 141 at 13-30, 606 at 30-80. Periods 25-1,344 days, median 490 |
| Star ids | Gaia DR3 -> TIC by a 0.006° MAST cone per star: 778 by the TIC's Gaia id, 8 by position + magnitude (`data/sample_all.csv`) |
| Data | TESS-SPOC full-frame light curves through the shared cache: **512 stars measured**, 271 have no TESS-SPOC light curve (mostly fainter stars, median T 13.3) and are recorded as *not measured* |
| Already known? | No star is a TOI or CTOI host (TOI list fetched 2026-11-27T03:08:43Z, CTOI 2026-11-27T03:27:41Z). 14 are hosts of NASA-confirmed planets (the companion itself in several, e.g. Gaia-4 b, Gaia-5 b, HR 810 b, HIP 66074 b, GJ 876); 26 have SPOC TCEs, none at the Gaia period itself; two sit near a whole-number ratio of it (TIC 264221307: 683.4 d ≈ 6 × 114.4 d; TIC 203227093: 44.6 d ≈ 3/8 × 119.1 d), which chance gives easily with ratios up to 10, and neither star shows a dip that passes the gates |
| Verdicts table | 41 of the stars had earlier `search.screened` rows (other searches, periods under 100 days); none had been searched at its Gaia period |
| Method | shared toolkit `tools/transit` at main `26f2576`: (1) single-dip search and gates `calibration/single_transit_gates_v2.yaml`; (2) repeating-dip search confined to the Gaia period ± 3σ, gates `calibration/periodic_gates_v6.yaml`. Both also run on the upside-down light curves of the same stars (the null). No cutoff changed |

## What happened (numbers from `data/numbers.json`)

1. **Single dips.** 410 real dips scored above 7 (signal-to-noise of one dip). The upside-down null gave 435; 14 of
   them passed every other gate, the strongest at 11.9 for a 3-hour dip. That is below the frozen cutoffs (30.93 for
   2-4 hour dips, 11.03 for 6 hours and longer), so **the frozen cutoffs stand**. Of the 410 real dips, **none passed
   every gate**; only one passed all but the strength cutoff (TIC 350709476, an 11-hour 0.29% dip at strength 7.7, below 11.03).
   First failures: dip at the edge of a data gap 234, a NASA pipeline signal at that time 45, a bump nearby 33, a star
   that already hosts a known planet 26, background change 18, others 54.
2. **Looked at by eye:** the 72 real dips stronger than 15 come from a handful of variable stars (TIC 436590739,
   418481948 and 158541117 have dips every few days; TIC 149030418 is a NASA-listed 1.74-day signal), or sit at
   sector edges and data gaps. None has the depth a Jupiter-size companion would make on that star (e.g.
   TIC 278593441: 0.36% seen, about 3% expected) except two deep dips at sector edges where the star's image position also moves, the mark of an instrument effect
   (TIC 445325022, TIC 262874385). Two other stars with strong dips have orbits Gaia sees nearly face-on (inclination
   15° and 61°), so their companions can't transit.
3. **Two dips at the Gaia period.** 360 stars had a long enough data span. On so narrow a period range the usual
   search score (SDE) means nothing, so we compared the box-search power with the upside-down powers instead. The
   26 real signals above the null's 90th percentile (power 576) were all vetted: none passes the light-curve checks
   (23 fail odd/even: the two "transits" are different, i.e. unrelated dips paired up). Upside-down: 36 vetted, none
   passes either.

## How much could this search see?

- **Coverage of each orbit** (`data/coverage.csv`, `scripts/s05_coverage.py`): TESS watched a median 15% of the
  possible transit times; 19 stars are covered at every orbital phase, 54 at more than half.
- **Expected yield:** if orbits were randomly tilted, 2.6 of the 783 companions would transit; TESS could have caught
  **0.54** of them (a 58% chance of seeing none even with perfect checks).
- **Fake companions** (`data/run/inject.jsonl.gz`, `scripts/s07_inject.py`): 40 dips of a Jupiter- or Saturn-size body
  with the right duration for the Gaia orbit, planted at random times with good data. **All 40 were found; 20 passed
  every single-dip gate** (Saturn-size 16 of 27, Jupiter-size only 4 of 13). The losses are deep, long dips that land
  near data gaps or edges (coverage 5, edge 2, flags 2), make the star look "not quiet" (4), land on a known-planet
  host (2), a bump (1) or a background change (1), and three 2-4%-deep
  dips of 4-6 hours that fall in the short-dip class with its high cutoff of 30.93. So the real yield expectation is
  about 0.27, and a clean negative was the likely outcome.
- **Nearly edge-on and fully covered:** Gaia puts two companions about 3° from edge-on and TESS saw every orbital phase:
  TIC 139745026 (35 Jupiter masses, 51.8 days; a transit would be about 6% deep) and TIC 24705587 (2.8 Jupiter
  masses, 33.7 days, around a very small red dwarf; a transit would be tens of % deep). Neither shows a dip. At these
  distances a transit needs the tilt within about 0.3-0.6° of edge-on, much finer than Gaia DR3 measures, so this is
  consistent with the orbits, not a contradiction.

## Weaknesses found (logged for the scorecard job, no gate changed)

- The single-dip gates keep only about half of planted brown-dwarf-size dips, and lose the biggest ones most (Jupiter-size
  4 of 13). Quiet-star (C10) and edge/coverage gates (C2, C3) are the main losses; a 4-6-hour, 2-4% dip is judged
  against the short-dip cutoff.
- The repeating-dip gates reject anything above 8 Earth radii (G3_size) and need 3 transits (G2_ntr), so they can't
  pass a transiting brown dwarf by design. Here nothing reached those gates.
- Vetting every window peak with the toolkit took ~8 per minute (archive look-ups on the network folder), so only peaks
  above the null's 90th-percentile power were vetted (same floor for real and upside-down).

## What a negative here means (and doesn't)

No transit of a Gaia DR3 low-mass companion is visible in TESS-SPOC data of 512 of the 783 host stars. It says little
about any one star: most orbits were only partly watched, and 271 stars were not measured. Gaia DR4 (December 2026)
will add many more and better orbits with transit times that can be predicted; the plan for that is in
`discovery-gaia-dr4/PLAN.md` (search 2b). Per-star results are in the shared verdicts table, sample
`gaia-dr3-lowmass-companions` (run ids in `provenance.json`).

## Files

- `data/sample_all.csv` (Gaia rows + TIC match), `data/coverage.csv` (orbit coverage, transit chance, expected depth)
- `data/run/search_*.jsonl.gz` (per-star search output, real and upside-down), `single_gated.jsonl.gz` (every dip above 7
  with all gate results), `window_triage.jsonl.gz` (vetted window peaks), `inject.jsonl.gz` (fakes)
- `data/numbers.json` (every number quoted above), `data/toi_in_sample.csv`, `data/ctoi_in_sample.csv` (empty)
- `scripts/s01..s07` in the order of `provenance.json` -> `how` (run from `data/`; gunzip `run/` first to re-run)
