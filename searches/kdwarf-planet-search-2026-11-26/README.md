# Planet run 3: 4,557 nearby K dwarfs (clean negative)

**In plain words:** we searched the TESS light curves of 4,557 nearby orange (K-type) dwarf stars for the small,
regular dips a planet makes when it passes in front of its star. We found many dips, but every strong one was
already known (a NASA/TESS candidate or a known planet), and every new one failed the cheap checks: the dips
came from a few one-off glitches, from the star's own spots, or from pairs of stars eclipsing each other.
**No new planet candidate.** Because nothing survived the cheap checks, no expensive tests were run, as designed.

Run 25-26 November 2026 by Claude (model `claude-opus-5-5`) for Derek. Project folder copy:
`discovery-tess-planets/candidate3/`.

## What was searched

| | |
|---|---|
| Stars | TESS-SPOC full-frame light curves, sectors 1-86; TIC temperature 3,900-5,200 K, radius < 0.9 Sun, dwarfs, closer than 150 pc, at least 10 sectors |
| Overlap with other runs | none (runs 1 and 2 were M dwarfs, cooler than 3,900 K) |
| Periods | 0.5 to 40 days |
| Method | the run-1/2 box search, with transit lengths and detrending stretched for K dwarfs (see PROCESS_NOTES.md) |

## What happened, step by step (numbers from `data/headline_numbers.txt`, re-derived by `scripts/headline.py`)

1. **Search:** all 4,557 stars searched, no errors. The best five signals per star were kept.
2. **Noise baseline:** the same search on every light curve flipped upside down. Anything it "finds" is noise.
   The strongest noise signal scored 37.2 on our dip/bump ratio (36.7 when flares are clipped the fair way).
   That became the detection cutoff (`calibration/periodic_gates_v3.yaml`).
3. **Above the cutoff:** 13 signals on 7 stars. All already known: TOI 1144.01, TOI 1759.01, TOI 4129.01 (known
   planets) and SPOC detections on the other four.
4. **Below the cutoff, looked at anyway:** 195 signals that were new at the time (dip/bump ratio > 2) went through the
   cheap checks. **0 passed.** Most failures: one or two transits carried the whole signal (126), wavy out-of-transit
   light (34), a secondary eclipse, which marks a binary star (19), unequal odd and even dips (9).
5. **Can the checks say yes?** The same checks on 69 known planets and candidates the search found: 43 pass (62%).
   So the checks are strict, but they do let real planets through.
6. **Does the search find known planets?** 68 of the 102 TESS planet candidates in this sample were among the
   top five signals of their star (67%).

## Things this run fixed or learned

- **A bug in the "already known?" check:** it only tried 2× and 3× period mix-ups. The search often locks onto
  4× or 5× the true period, which let two known false positives (TOI 409.01, TOI 284.01) look new. Fixed: every
  ratio up to 10 is tried, and the eye-check now uses the full phase fold.
- **The old score (SDE) broke on active K dwarfs**, giving values up to 10^12 on noise. It was replaced by the dip/bump ratio.
- **White-noise error bars overstate odd/even differences** on spotted stars (4-17σ became 0.3-1.7σ with real scatter).
- **New consistency check:** a real planet makes similar dips each orbit (median/mean single-dip depth 0.87-1.10 for
  known planets that pass); glitch-built signals give 0.1-0.46.
- **The noise baseline contains real astrophysics** (stars that brighten periodically), so the cutoff is conservative.
  The next run should add fake-transit injection to measure what the search can find.

## What a negative here means (and doesn't)

It does **not** mean these stars have no planets. The cutoff is high (only very strong signals clear it), and the checks
lose about a third of real planets. It means: no strong, clean, new periodic transit around these 4,557 stars in TESS
sectors 1-86. Per-star results are in the shared verdicts table, sample `K-dwarfs` (run ids `2026-11-26_K-dwarfs_387507`
real, `2026-11-26_K-dwarfs_3262a6` upside-down null).

## Files

| Path | What |
|---|---|
| `PROCESS_NOTES.md` | every gate, threshold and change versus the earlier runs |
| `numbers.md` | headline numbers with their source files |
| `scripts/` | search (`srchk.py`, null `srchk_inv*.py`), vetting (`vet.py`, `oe2.py`), gates and self-test (`gates.py`), gate runner (`applyg.py`), novelty (`known.py`), numbers (`headline.py`), verdicts writer |
| `data/` | per-star search results (gzipped), all peaks with G0/G0b, gate results per signal, TOI list used |
| `figures/` | full phase folds of three near-misses (two turned out to be known false positives at 1/5 and 1/4 of the period) |

Light curves are not committed: `scripts/fetch.py` re-downloads them from MAST (urls built from `data/targets3.csv`;
see PROCESS_NOTES). Lists used: ExoFOP TOI/CTOI downloaded 2026-11-25 23:39 UTC, SPOC TCE files 2026-11-26 00:06 UTC.
AI assistance: all code and analysis by Claude, directed by Derek.
