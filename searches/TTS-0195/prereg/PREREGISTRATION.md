# Fresh blind set A: real planets and false positives for grading DIPLO 0.8 and 0.9

Written 5 Dec 2026, before any star was drawn. Test bench item A of the DIPLO roadmap. The random draw uses a seed
taken from the SHA-256 hash of this file, so nothing in it can change after the draw without changing the stars.
Any change after the draw goes in `DEVIATIONS.md` with a date and a reason.

## Question

Does a change to the pipeline keep more real planets, on the kinds of star it was written for (big and old stars with
long transits; restless stars), without letting more false positives through? The set is for grading two releases:
**0.8** (the flatness check stops rejecting long transits) and **0.9** (small dips on restless stars). It is not
used to design either.

## Rules for the stars (fixed before the draw)

Pools are built with `tools/fresh_scorecard.py` (`toi_pools`), the same code the fresh scorecard uses, from the live
NASA TOI list of the draw day and the TESS-SPOC target lists.

```yaml
set: FBS-A
toi_pool:
  planet: [CP, KP]
  false_positive: [FP]
  period_days: [0.5, 100]
  radius_earth_max: 30
star_pool:
  spoc_ffi_sectors_min: 2
quotas:
  planets:        {big_star: 32, long_transit: 8, restless: 25, ordinary: 15}
  false_positives: {big_star: 20, long_transit: 5, restless: 15, ordinary: 20}
strata:
  big_star: {radius_rsun_min: 1.5, or_logg_below: 4.1}
  long_transit: {duration_hours_min: 5, not: big_star}
  restless: {wander_top_fraction: 0.3333, among: "eligible stars that are neither big_star nor long_transit"}
```

A star is eligible if it is a settled TOI (disposition CP or KP = planet, FP = false positive, the same in the live
list), has exactly one TOI, a period of 0.5 to 100 days with epoch and duration listed, a listed planet size under 30
Earth radii, at least two TESS-SPOC full-frame sectors, and has **never been used** (below).

### Never used: what is excluded

A star is dropped if its TIC number appears in any of:

- the verdicts table, every run except the TOI answer-key study and its Gaia-only run (so every calibration, scorecard,
  deep-FP-line, Trackway, hunt and earlier blind or fresh run);
- every tracked file of `derek/transit-trials` (cases, searches, calibration, tests, docs, scorecard inputs; this
  includes the **subgiant hunt samples TTS-0092 and TTS-0096 to TTS-0113** that the DIPLO 0.8 thread uses as design
  and sealed fakes) and of `derek/diplo` (Trackway set, tests, calibration);
- the 40 stars of the earlier blind test (TTS-0057) and the fresh scorecard sets (FS-01, TTS-0069);
- every TIC named in the project files of the hourly-search ledger and its star lists, the fresh-scorecard folder, the
  earlier blind tests, the follow-up and exomoon folders.

The full list (with the count per source) is kept in the project folder; the repository holds its hash and counts only.
Listing a star in a catalogue copy is not using it (the same exception the fresh scorecard makes).

### Restless

For each eligible star that is neither `big_star` nor `long_transit`, `scripts/wander.py` measures **wander_ppm** from
its TESS-SPOC light curve: the slow (6-hour) scatter left after removing what white noise alone gives, median over
sectors. It reads no label. The third of those stars with the largest wander is `restless`; the rest are `ordinary`. A
star with no measurable light curve cannot be placed and is left out of the pool (unmeasured, never "quiet").
`big_star` and `long_transit` stars are not split by wander.

### Draw

Inside each class (planet or false positive) and stratum, stars are sorted by TIC and drawn without replacement with
numpy `default_rng(seed)`, seed = the first 16 hex digits of this file's SHA-256 as an integer, strata in the order
listed above. If a stratum has fewer eligible stars than its quota, all of them are taken and the shortfall is recorded
in `data/draw.json`; nothing is topped up from another stratum. Then all stars are shuffled together and given blind
ids **FB-001 upward**.

## Size, and what it can show

80 planets and 60 false positives (140 stars). With 32 planets on big stars, a rate near 50% has a 95% Wilson range of
about 33 to 67%; over all 80 planets, about 39 to 61%. The real comparison is **paired**: the same stars before and after
a release, counting stars that flip (gained b, lost c; an exact sign test on b + c). Thirty-two big-star planets are
enough to see a gain of eight or more with nothing lost (p about 0.008); a gain of five with none lost is p about 0.06
(not enough). With 60 false positives, "none let through" means under 5% (3/60). A release that loosens a test and
lets one or two false positives through is reported with the exact counts and the 95% range, never as "no change".
Fractions from fewer than about 200 trials always carry their Wilson range.

## Keeping it blind

- `scripts/draw.py` writes `data/sample.csv` (blind id, TIC, TOI period, epoch, duration, depth). It carries **no TOI
  number, no disposition, no label, no stratum and no wander value**: the stratum can hint at the answer (false
  positives sit on big stars more often), so it lives only in the sealed key, and the grader sees it only in the score.
- The **answer key** (`answer_key.json`: blind id, TIC, TOI, disposition, label, stratum, random salt) is written
  only to `/mnt/project-files/blind-test/FBS-A/sealed/`, read-only. Its SHA-256 is in `prereg/HASHES.txt` and
  `docs/blind_tests/SEALS.csv` before anyone runs the method.
- Nobody opens the key before a release's calls are saved. `scripts/score.py` is the only code that reads it; it refuses a
  key whose hash does not match, and a results file made without a saved config.
- The labels are public on ExoFOP, so this is not secret from the world. It means the stars were chosen by a rule and a
  seed nobody picked, and the code that judges them cannot see the answers.

## How the set is graded (fixed; read GRADING.md)

Each release is graded **once**, as a paired comparison with the release before it, on the same 140 stars, with the
same rules for the signal as TTS-0057 (the TOI period is handed to the vetting step; the search-detection gate and the
"already on a NASA list" gates are left out). Pass marks for the release are written down and hashed before the run
(`GRADING.md`, step 1). After a release is graded the set may be graded for **one more** release (0.9 after 0.8), under
the totals-only rule; after that it is spent. No one tunes on it, ever. See `GRADING.md`.
