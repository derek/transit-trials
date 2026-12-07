# Fresh blind set E: giant planets, small planets and multi-planet stars from the stars set D could not use

Written 7 Dec 2026 (PT: early morning), before any star was drawn. Fresh blind set D
([TTS-0228](../../TTS-0228/README.md)) used up every never-named confirmed planet. Since 7 Dec 2026 a star the project
only *lightly touched* (it was matched against a list, or studied with a different method such as eclipse timing, a
Kepler cross-check or a Gaia look-up, and the transit search and vetting tests never ran on it) may enter a sealed set
if it is reported apart ([docs/BLIND_TESTS.md](../../docs/BLIND_TESTS.md#what-counts-as-used-from-7-dec-2026), TT PR 607,
`tools/blind_use.py`). Set E is the first set built that way. It follows set D's design (planets and false positives
by listed size, a multi-planet group, one TOI per star, any TESS light curve, reusable grading) so the same grading
code works on it. The random draw uses a seed taken from the SHA-256 hash of this file, so nothing in it can change
after the draw without changing the stars. Any change after the draw goes in `DEVIATIONS.md` with a date and a reason.

**What differs from set D, at a glance**

| | Set D | Set E |
|---|---|---|
| Stars allowed | never named anywhere | never named **or lightly touched** (`tools/blind_use.py`) |
| Sources reported apart | never used, development half | never used, **lightly touched**, development half |
| Groups | `single` (every size), `multi` | **`giant`**, **`small`** (small and mid), `multi` |
| Development-half planets | all that were left | giants capped at 60 so the rest stay in reserve; every small, mid and multi one |
| Grading | ten grades per group and mode | the same, from the start |

## Questions

Set E is not tied to one release. It is the second sealed set for the search-mode fix and for Peel, so a change can
be checked on stars that set D's grades never touched, and it is the first test of how a change does on stars that were
lightly touched. A plan registered before a run names the group and the question. The standing questions are:

1. **Group `giant`** (giant planets 8 to 30 Earth radii and giant-sized false positives, mostly two stars eclipsing
   each other). Does a change keep more confirmed giant planets without letting more false positives through?
2. **Group `small`** (planets under 8 Earth radii and mid-sized false positives). Does a change settle small planets
   that end *not settled* now, and keep more of them?
3. **Group `multi`** (a planet on a star with two or more listed signals, the weaker signal preferred). Does a change
   keep more of the weaker planets, and more of the star's other signals?

The thread that drew the set designs nothing and runs nothing on it. A thread that grades it never sees the stars
before its grade.

## Rules for the stars (fixed before the draw)

```yaml
set: FBS-E
inputs:
  toi.pkl: e19b75477e4c41aa4b6839b4ececd184dd1b4b54eb88b9540e105fed4ecc7fe4
  used.json: 6987903a420e14973ff8958cc232f2ac16134eaee2853178c4133fe9398ef084
  by_source.json: d0573b30882c8021104e428252c47aaa10f0b9cb6299908e1ac9ab693a2c5973
  star_use.json: a88b1c5ce77a967aa0222c9289279812de72992878144b41b28a2fa158a6c768
  sectors.json: b47bc0a5c6554991a79e7bd07ed001353c90aad437599ca46bc20a6039b33410
  pscomppars.csv: 7ffe6481d99890dcb44a8548c83e57f34be2d3858d1a38e29659a7f87c178da3
toi_pool:
  planet: [CP, KP]
  planet_archive_period_tol: 0.01
  false_positive: [FP]
  period_days: [0.5, 100]
  radius_earth_max: 30
star_pool:
  spoc_ffi_sectors_min: 0
  any_sectors_min: 1
dev_half: {include: true, classes: [planet]}
strata:
  multi: {signals_on_star_min: 2}
  small: {radius_earth_max: 4}
  mid: {radius_earth_max: 8}
  giant: {radius_earth_max: 22.4}
strata_order: [multi, small, mid, giant, oversize, multi_light, small_light, mid_light, giant_light, oversize_light, multi_dev, small_dev, mid_dev, giant_dev, oversize_dev]
quotas:
  planet:         {multi: all, small: all, mid: all, giant: all, oversize: all,
                   multi_light: all, small_light: all, mid_light: all, giant_light: all, oversize_light: all,
                   multi_dev: all, small_dev: all, mid_dev: all, giant_dev: 60, oversize_dev: all}
  false_positive: {multi: all, small: all, mid: all, giant: all, oversize: all,
                   multi_light: all, small_light: all, mid_light: all, giant_light: all, oversize_light: all}
groups:
  giant: [giant, oversize]
  small: [small, mid]
  multi: [multi]
```

A TOI is eligible if it is settled in the TESS team's list exactly as for set D: planets are CP or KP **and** in the
NASA Exoplanet Archive's confirmed-planet table for the same star at the TOI period (within 1%; the table was fetched
fresh on 7 Dec 2026, 6,476 planets); false positives are TFOPWG FP; the same disposition in the frozen live list (fetched
6 Dec 2026, 5:28 PM PT); a period of 0.5 to 100 days with epoch and duration listed; a listed planet size under 30 Earth
radii; at least one sector of any TESS light curve; and the star is **not used** (below). Pools as in sets A to D: the
held-out half of the TTS-0011 TOI answer key and TOIs settled after that key was built, plus development-half
planets.

### Used, lightly touched, never named

`scripts/build_inputs.py` scans the repositories (`derek/transit-trials` and `derek/diplo`), every project-file folder
(except `shared-data`, `uploads`, sealed keys, the frozen inputs of sets B to E and the seven whole-catalogue copies
set C listed), and the verdicts table, as set D did. It then merges those by-source lists with the by-source lists of
sets A to D (their own sample stars are in the repository, so they are used) and runs `blind_use.classify` over the
verdicts table's rows. The result is frozen in `star_use.json` (hash above):

- **used** (168,390 stars): excluded. Includes all 281 stars of set D (checked: 281 of 281 used).
- **lightly touched** (21,594 stars, all named only on the allow-list in `tools/blind_use.py`): eligible, reported apart.
- Any star in neither list was never named: eligible, reported as `fresh`.

Every star in the key carries `source` (`fresh`, `light` or `dev_half`) and `lightly_touched` (true or false). `source`
is decided in the order development half, lightly touched, never named; a development-half planet that was also lightly
touched stays `dev_half` and has `lightly_touched` true, so a grade can report either cut. False positives come only
from the fresh and lightly touched pools: the answer key's development-half false positives helped design the
Gaia-catalogue gates, which exist to catch false positives, so they stay out (as in sets C and D).

### Groups and strata

Same size rule as set D, from the TOI's listed planet size: `small` under 4 Earth radii, `mid` 4 to 8, `giant` 8 to 22.4
(DIPLO's giant gates), `oversize` 22.4 to 30. `multi` is decided first for planets on a star with two or more listed
signals that are not settled false alarms (FP, FA). False positives go by size only. The `giant` group is the giant
and oversize strata, `small` is small and mid, `multi` is multi. A stratum suffix `_light` or `_dev` marks the source.

**One TOI per star, the weaker one preferred**, as set D: among eligible TOIs that are not the deepest signal on the star,
else all; the key lists the star's other signals.

### Development-half planets

As in sets C and D (Derek chose it for set C on 6 Dec 2026): those stars were used once, in November 2026, to design
the Gaia-catalogue vetting gates; their TESS light curves were never used to choose a cleaning, a cutoff or a setting.
Only planets come from it, always reported apart. Set E takes **every** small, mid and multi one and 60 of the
giants (the dry run found 185 eligible giants in the development half). The rest stay in reserve for a later set. The cap
keeps a set that already holds about 100 lightly touched giants from being mostly development half.

## Size, and what it can show

Eligible in the dry run (counts only; no method run, no outcome seen; the seeded one-TOI-per-star choice can move a
count by one or two):

| Stratum | Planets: never named | Planets: lightly touched | Planets: development half | False positives: never named | False positives: lightly touched |
|---|---|---|---|---|---|
| giant | 0 | 100 | 60 of 185 | 34 | 20 |
| oversize | 0 | 1 | 0 | 0 | 6 |
| small | 0 | 5 | 8 | 0 | 0 |
| mid | 0 | 2 | 4 | 9 | 0 |
| multi | 0 | 4 | 8 | none eligible | none eligible |
| **total** | **0** | **112** | **80 of 205** | **43** | **26** |

261 stars (192 planets and 69 false positives). No never-named confirmed planet is left, so every confirmed planet here
is lightly touched or from the development half. Left after the draw: 125 development-half giant planets.

- **Group `giant`.** 161 giant planets (100 lightly touched, 60 development half) against 60 giant-sized false
  positives (34 never named, 20 lightly touched, 6 oversize). None of the 60 false positives let through means under
  3/60 = 5% (95%); any let through is reported with the count and its range, never as "no change". With 161 planets a
  rate near 50% has a 95% range of about 42 to 58%; a paired gain of 6 with none lost is p about 0.03.
- **Group `small`.** 19 planets (13 small, 6 mid) and 9 mid-sized false positives. This is **too few to show
  anything but a large change**: even 5 gained and none lost is p = 0.06. Treat its grades as a first look, always with
  the range, and never as a pass mark by themselves.
- **Group `multi`.** 12 planets (4 lightly touched, 8 development half), about 10 of them the weaker signal on their
  star, no false positives. The same limit as `small`; the other-signal count adds a little.
- The real comparison is **paired**: the same stars on the release before and the release with the change, counting
  stars that flip.

What it cannot say: periods of 0.5 to 100 days only; giants dominate (small, mid and multi-planet stars are scarce
everywhere, the supply study of 7 Dec 2026 says why); **most planets here were looked at by some other method before**
(lightly touched, or development half), which is why they are reported apart, and a grade that does better on
never-named stars than on lightly touched ones would say so; and the stars follow what was left, not the real sky.

## Keeping it blind

- `scripts/draw.py` writes `data/sample.csv` (blind id, TIC, TOI period, epoch, duration, depth). It carries **no TOI
  number, no disposition, no label, no stratum, no group, no source and no other signals**.
- The **answer key** (blind id, TIC, TOI, disposition, label, stratum, size, source, whether lightly touched, other
  signals on the star, tags, random salt) is written only to `/mnt/project-files/blind-test/FBS-E/sealed/`, read-only. Its
  SHA-256 is in `prereg/HASHES.txt` and `docs/blind_tests/SEALS.csv` before anyone runs the method. The frozen inputs stay in the
  project folder: they name every TOI star, and every TIC named in the repository counts as used.
- Nobody opens the key before a release's calls are saved. `scripts/score.py` is the only code that reads it.
- The thread that drew the set runs nothing on it and designs no release. A grading thread is told only that the set
  is sealed and where the sample and the grading rules are; it must not look up the stars.
- The labels are public on ExoFOP and the Exoplanet Archive. Blind here means the stars were chosen by a rule and a seed
  nobody picked, and the code that judges them cannot see the answers.

## How the set is graded (fixed; read GRADING.md)

Reusable from the start: each group has ten grades per mode (`given` and `search`), counted by `tools/blind_budget.py`
(every run of `scripts/score.py` counts, a failed one too), per-star results sealed in `sealed/per_star/`, with the plan
registered before the run, totals only, and the retire rules of docs/BLIND_TESTS.md. A plan contains the line
`Groups graded: giant`, `Groups graded: small` or `Groups graded: multi`. Every run writes a call for all 261 stars; only
the named group is scored. A label-blind TRICERATOPS check on kept stars adds a `tier` column (GRADING.md).
