# Fresh blind set B: confirmed planets and confirmed false positives for grading DIPLO 0.10, 0.11 and 0.13

Written 6 Dec 2026, before any star was drawn. Successor to fresh blind set A ([TTS-0195](../../TTS-0195/README.md)),
which is spent once DIPLO 0.9 is graded. The random draw uses a seed taken from the SHA-256 hash of this file, so
nothing in it can change after the draw without changing the stars. Any change after the draw goes in `DEVIATIONS.md`
with a date and a reason.

## Question

Does a release keep more real planets, on the kinds of star and data it was written for, without letting more false
positives through? The set is for grading three releases, in this order:

- **0.10**: the hold-out test says "not measured" instead of failing real planets whose period drifts over a long gap
  between sectors. Its stars: full-frame data with a year or more between the first and last sector.
- **0.11**: correct exposure times (30 minutes) for full-frame sectors 14 to 26 (the 2019-20 northern sky). Its stars:
  any full-frame sector from 14 to 26.
- **0.13**: NASA's 2-minute light curves and the MIT Quick-Look (QLP) light curves, not only TESS-SPOC full-frame ones.
  Its stars: fewer than two TESS-SPOC full-frame sectors, so today DIPLO says "not measured: no data".

It is not used to design any of them. If the roadmap renumbers these releases, the set grades the same three changes.

## What changed from set A, and why

1. **Planets are professionally confirmed twice over** (Derek, 6 Dec 2026: test on professionally confirmed planets and
   TFOPWG false positives, not on candidates). A planet must be CP or KP in the TOI list **and** be in the NASA Exoplanet
   Archive's confirmed-planet table for the same star at the TOI period (within 1%). False positives are TFOPWG FP.
   No PC, APC or FA, and no project candidate.
2. **Stars with only 2-minute or QLP light curves are allowed** (set A needed two TESS-SPOC full-frame sectors), so
   that 0.13 has stars to grade. They form their own stratum.
3. **Strata follow the data, not the star**: which sectors exist and how far apart they are. Every star also carries
   label-free tags in the sealed key (number of full-frame, 2-minute and QLP sectors; any sector 14-26; years between
   first and last full-frame sector; big or old star), so each release's plan can name its subgroup across strata.
4. **Two grading modes.** Set A judges the TOI's own period with the search score left out. That cannot see a
   change to the search itself (the catch found while preparing 0.9). Set B is graded in a `given` mode (as set A) and
   a `search` mode (DIPLO searches the star itself, with its search score), and each release's plan says which mode is
   the headline before the run. See GRADING.md.
5. **The inputs are frozen and hashed here**: the TOI list, the used-stars list, the sector lists and the archive
   table are copied to the project folder and their SHA-256 written below before the draw, so the draw can be re-run
   exactly and cannot be re-run on different inputs.

## Rules for the stars (fixed before the draw)

Pools are built with `tools/fresh_scorecard.py` (`toi_pools`), the same code set A and the fresh scorecard use, from the
frozen copies below (built by `scripts/build_inputs.py`; project folder `blind-test/FBS-B/inputs/`).

```yaml
set: FBS-B
inputs:
  toi.pkl: f746fb36c2648b10336893d2beddfb817ad9ab16acbcc4c4ac4994aff1f6fdb2
  used.json: 0e219071e83e59139c8b492c4340b199b42ae115158f2e3d560ae0deef016a17
  sectors.json: b47bc0a5c6554991a79e7bd07ed001353c90aad437599ca46bc20a6039b33410
  pscomppars.csv: df1dd53f3fb92e58872a36b2c2277be3a301b992fb43b05a1fb85a778e39c19b
toi_pool:
  planet: [CP, KP]
  planet_archive_period_tol: 0.01
  false_positive: [FP]
  period_days: [0.5, 100]
  radius_earth_max: 30
star_pool:
  sectors_any_min: 2
strata_order: [other_lc, north_y2, gap_year, short_span]
strata:
  other_lc: {ffi_sectors_below: 2}
  north_y2: {ffi_sectors_min: 2, any_ffi_sector_in: [14, 26]}
  gap_year: {ffi_sectors_min: 2, ffi_span_sectors_min: 13, not: north_y2}
  short_span: {ffi_sectors_min: 2, rest: true}
quotas:
  planets:         {other_lc: 15, north_y2: 21, gap_year: 40, short_span: 2}
  false_positives: {other_lc: 25, north_y2: 20, gap_year: 25, short_span: 10}
grades:
  releases: ["0.10", "0.11", "0.13"]
  modes: [given, search]
```

A star is eligible if it is a settled TOI in the two pools `toi_pools` reads (the held-out half of the TTS-0011 answer
key, and TOIs settled after that key was built), with the same disposition in the frozen live list; has exactly one
TOI; a period of 0.5 to 100 days with epoch and duration listed; a listed planet size under 30 Earth radii; for planets,
a NASA Exoplanet Archive confirmed planet on the same TIC with a period within 1% of the TOI period; at least two
distinct TESS sectors among TESS-SPOC full-frame, SPOC 2-minute and QLP light curves (each archive's per-sector target
list, sectors 1 to 110); and has **never been used** (below).

Strata, taken in this order (a star goes in the first that fits):

- `other_lc`: fewer than two TESS-SPOC full-frame sectors (its data are 2-minute and/or QLP). For 0.13.
- `north_y2`: two or more full-frame sectors, at least one of them sector 14 to 26. For 0.11.
- `gap_year`: two or more full-frame sectors, first and last at least 13 sectors (about a year) apart. For 0.10.
- `short_span`: the rest (full-frame sectors all within a year). A small control.

Most `north_y2` stars also have a gap of a year or more; that is why the tags exist. 0.10's subgroup is every star with
the gap tag, in any stratum.

### Never used: what is excluded

A star is dropped if its TIC number appears in any of (`used.json`, counts per source in `data/draw.json`):

- the verdicts table, every run except the TOI answer-key study and its Gaia-only run;
- every tracked file of `derek/transit-trials` and `derek/diplo` (this includes set A's sample, TTS-0195, and the
  subgiant samples TTS-0092 and TTS-0096 to TTS-0113);
- the 40 stars of TTS-0057 and the fresh scorecard sets;
- set A's whole exclusion list (`blind-test/FBS-A/exclusions_by_source.json`), so nothing set A left out comes back;
- every TIC named in these project-file folders: hourly-searches (ledger, star lists and the NASA leftovers pool),
  fresh-scorecard, blind-test, followup, diplo-handoff, exomoons, diplo-0.8, trackway, strata, toolkit-fixes,
  test-report, profiling, blind-test-protocol, dr4-star-checks, dr4-toi-prep, ember-recheck.

Not read: sealed answer keys (never opened by anyone), and set A's `wander_pool.csv`, a label-free brightness
measurement of set A's candidate pool on which no method was run and no outcome was seen. Listing a star in a
catalogue copy is not using it (the same exception the fresh scorecard and set A make).

### Draw

Inside each class (planet or false positive) and stratum, stars are sorted by TIC and drawn without replacement with
numpy `default_rng(seed)`, seed = the first 16 hex digits of this file's SHA-256 as an integer, planets first, strata
in `strata_order`. If a stratum has fewer eligible stars than its quota, all are taken and the shortfall is recorded in
`data/draw.json`; nothing is topped up from another stratum. Then all stars are shuffled together and given blind ids
**FB2-001 upward**. What is left in the pool is recorded as counts only.

## Size, and what it can show

78 planets and 80 false positives (158 stars). The dry run before this file was written found about 100 eligible
confirmed planets (17 other_lc, 26 north_y2, 55 gap_year, 2 short_span) and 318 false positives (103, 71, 117, 27), so
the draw leaves about 22 planets and 238 false positives for a later set, before new TOIs settle.

- All 78 planets: a rate near 50% has a 95% Wilson range of about 39 to 61%.
- `north_y2` (21 planets): a gain of 6 with none lost is p about 0.03 (exact sign test); 5 with none lost is p about 0.06.
- Gap tag (about 60 planets across `north_y2` and `gap_year`): enough to see a gain of 6 or more one way.
- `other_lc` (15 planets): before 0.13 most of these are "not settled", so 0.13 is graded on how many it now keeps and how
  many false positives it lets through, not as a paired gain; 8 of 15 kept is 30 to 75%.
- 80 false positives: none let through means under 4% (3/80). A release that lets one or two through is reported with
  the exact counts and the 95% range, never as "no change".

The real comparison is **paired**: the same stars before and after a release, counting stars that flip. Fractions from
fewer than about 200 trials always carry their Wilson range.

## Keeping it blind

- `scripts/draw.py` writes `data/sample.csv` (blind id, TIC, TOI period, epoch, duration, depth). It carries **no TOI
  number, no disposition, no label, no stratum and no tag**.
- The **answer key** (blind id, TIC, TOI, disposition, label, stratum, tags, random salt) is written only to
  `/mnt/project-files/blind-test/FBS-B/sealed/`, read-only. Its SHA-256 is in `prereg/HASHES.txt` and
  `docs/blind_tests/SEALS.csv` before anyone runs the method. The frozen inputs stay in the project folder too: they name
  every TOI star, and every TIC named in the repository counts as used.
- Nobody opens the key before a release's calls are saved. `scripts/score.py` is the only code that reads it.
- The thread that drew the set runs nothing on it and designs no release.
- The labels are public on ExoFOP and the Exoplanet Archive, so this is not secret from the world. It means the stars
  were chosen by a rule and a seed nobody picked, and the code that judges them cannot see the answers.

## How the set is graded (fixed; read GRADING.md)

Each release is graded **once per mode**, as a paired comparison with the release before it, on the same 158 stars.
Pass marks and the headline mode are written down and hashed before the run. Totals only until the last planned
release (0.13) is graded; after that the set is spent. No one tunes on it, ever.
