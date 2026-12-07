# Fresh blind set D: confirmed planets and false positives for DIPLO's search mode and multi-planet stars

Written 7 Dec 2026, before any star was drawn. Fresh blind set B ([TTS-0199](../../TTS-0199/README.md)) was spent by
the Cadence grade the same night (PR 584), and set C ([TTS-0209](../../TTS-0209/README.md)) is kept for the
restless-star change only. Set D is for the next two science changes: the search path keeping very few confirmed
planets (derek/diplo `docs/ideas/search-mode-keeps-few-planets.md`: giant-sized signals never reach the giant gates, and
small ones end *not settled* when the shape test cannot measure them), and Peel (`docs/ideas/peel-found-signals.md`:
test each weaker signal with the stronger ones taken out). The random draw uses a seed taken from the SHA-256 hash of
this file, so nothing in it can change after the draw without changing the stars. Any change after the draw goes in
`DEVIATIONS.md` with a date and a reason.

**What differs from sets B and C, at a glance**

| | Set B | Set C | Set D |
|---|---|---|---|
| Groups | by light-curve data | by restlessness | by **planet size**, plus a **multi-planet** group |
| Stars with several TOIs | left out | allowed, random TOI | allowed; the **weaker** signal is preferred |
| TESS-SPOC full-frame sectors | 2+ (or 2-min / QLP group) | 2+ | **any TESS light curve**; stars with 2+ reported on their own line |
| Development half of TTS-0011 | no | restless planets only | **planets, every group, reported apart** |
| Graded by | release, once per mode | one change, once per mode | **group**, once per mode |

## Questions

1. **Group `single`** (one change, expected next: search mode). When DIPLO searches a star itself, does the change keep
   more confirmed planets, giant-sized ones above all, without letting more giant-sized false positives (mostly two
   stars eclipsing each other) through? Does it settle small planets that now end *not settled*?
2. **Group `multi`** (one change, expected after: Peel). On stars with two or more listed transiting signals, does the
   change find and keep more of the weaker planets, and more of the star's other signals?

The set is not used to design either change. The thread that drew it designs nothing, and a thread that grades it
never sees the stars before its grade.

## Rules for the stars (fixed before the draw)

```yaml
set: FBS-D
inputs:
  toi.pkl: e19b75477e4c41aa4b6839b4ececd184dd1b4b54eb88b9540e105fed4ecc7fe4
  used.json: 8b455b21f8867f22e536bba94c0411b8f10b25b72cb5018c20cf74a0593f33bf
  sectors.json: b47bc0a5c6554991a79e7bd07ed001353c90aad437599ca46bc20a6039b33410
  pscomppars.csv: 81c37e8329dcb6dcc3e4804daa11a0bf08b30c94537f2784760b435d7904ef0f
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
strata_order: [multi, small, mid, giant, oversize, multi_dev, small_dev, mid_dev, giant_dev, oversize_dev]
quotas:
  planet:         {multi: all, small: all, mid: all, giant: all, oversize: all,
                   multi_dev: all, small_dev: all, mid_dev: all, giant_dev: 39, oversize_dev: all}
  false_positive: {multi: all, small: all, mid: 24, giant: 60, oversize: all}
groups:
  single: [small, mid, giant, oversize]
  multi: [multi]
```

A TOI is eligible if it is settled in the TESS team's list: planets are CP or KP **and** in the NASA Exoplanet Archive's
confirmed-planet table for the same star at the TOI period (within 1%; the table was fetched fresh on 7 Dec 2026, 6,476
planets); false positives are TFOPWG FP; the same disposition in the frozen live list; a period of 0.5 to 100 days with
epoch and duration listed; a listed planet size under 30 Earth radii; at least one sector of any TESS light curve
(TESS-SPOC full frame, SPOC 2-minute or QLP); and the star has **never been used**
(below). Pools as in sets A, B and C: the held-out half of the TTS-0011 TOI answer key and TOIs settled after that key
was built, plus development-half planets (next section).

**Why any TESS light curve.** Requiring two TESS-SPOC full-frame sectors, as set C did, leaves 4 fresh giant planets
and 48 giant-sized false positives instead of 21 and 94 (dry run): many giants sit on bright stars that have only
2-minute or QLP light curves. Today's DIPLO reads TESS-SPOC full-frame light curves by default; 2-minute and QLP
(Cadence) and light curves from the images (Mosaic) are on its roadmap. A star a release cannot read is *not settled*
for both releases of a paired grade, so it never flips and never helps; it only makes rates lower. So every grade also
reports, on its own line, the stars with two or more TESS-SPOC full-frame sectors (key tag `n_ffi`, group
`tag:ffi_2plus`), and a plan may make that line its headline.

### Groups and strata

The size is the TOI's listed planet size, from the TESS team's list (not DIPLO's). The cut at 22.4 Earth radii is the
upper edge of DIPLO's giant gates (`giant_gates_v1`: 8 to 22.4); 8 is their lower edge.

| Stratum | Rule | Group |
|---|---|---|
| `multi` | a **planet** on a star with 2 or more listed signals that are not settled false alarms (FP, FA) | multi |
| `small` | listed size under 4 Earth radii | single |
| `mid` | 4 to 8 | single |
| `giant` | 8 to 22.4 (DIPLO's giant-gate range) | single |
| `oversize` | 22.4 to 30 (above the giant gates: should still be caught) | single |

`multi` is decided first, so a planet in a multi-signal system is never also in a size stratum; its size is kept as a
tag (`size_group`). False positives go by size only (no eligible false positive sits on a multi-signal star). A
`_dev` suffix marks development-half planets.

**One TOI per star, the weaker one preferred.** On a star with several eligible TOIs, the seeded generator chooses
among those that are **not the deepest signal on the star** (by listed depth, among all its signals that are not FP or
FA); if only the deepest is eligible, it is taken. The weaker signal is the one a multi-signal change must find. The key
records every other listed signal on the star (TOI, disposition, period, depth), how many are confirmed, and whether the
chosen one is the deepest, so a grade can count the star's other planets too.

### Development-half planets (why, and how they are kept apart)

Fresh confirmed planets are scarce: the dry run found **40** never-used confirmed planets in the fresh pools (21 giant,
12 multi, 6 small, 1 mid), which cannot test small planets (6) at all. So development-half planets of the TTS-0011
answer key are added, as Derek chose for set C on 6 Dec 2026, with the same reasoning: those stars were used once, in
November 2026, to design the Gaia-catalogue vetting gates (RUWE, radial-velocity scatter, eclipsing neighbours). Their
TESS light curves were never used to choose a cleaning, a cutoff or a setting, and none is in a scorecard, Trackway,
known-answer list, the TTS-0055 small answer key or any later hunt (the never-used rules below still apply; set C's
40 restless development-half planets are excluded through its sample). Only planets come from it; every false
positive is fresh. **Fresh and development-half planets are always reported apart**, and a headline says which. Because
the Gaia-catalogue gates were designed on these stars, a planet from them failing or passing one of those gates is
read with that in mind.

### Never used: what is excluded

A star is dropped if its TIC number appears in any of (`used.json`, counts per source in `data/draw.json`):

- the verdicts table, every run except the TOI answer-key study and its Gaia-only run;
- every tracked file of `derek/transit-trials` and `derek/diplo` on 7 Dec 2026 (sets A, B and C's samples, the
  scorecards, known answers, Trackway sets, every release bench, set B's Cadence grade);
- sets A, B and C's whole exclusion lists;
- every TIC named in every project-file folder, including set B's runs and grades in `blind-test/FBS-B/`, except
  `shared-data` (catalogue copies and the shared cache) and `uploads`, sealed keys, the frozen inputs of sets B and C,
  set A's label-free wander table, and the seven whole-catalogue copies set C listed (`scripts/build_inputs.py`).

187,796 stars in all, 487 more than set C.

### Draw

Inside each class (planet, false positive) and stratum, in `strata_order`, planets first, stars are sorted by TIC and
drawn without replacement with numpy `default_rng(seed)`, seed = the first 16 hex digits of this file's SHA-256 as an
integer (the same generator first makes the one-TOI-per-star choices). `all` takes every eligible star. A stratum with
fewer stars than its quota gives all it has, the shortfall is recorded in `data/draw.json`, and nothing is topped up
from another stratum. Then all stars are shuffled together and given blind ids **FB4-001 upward**. What is left is
recorded as counts only.

## Size, and what it can show

Eligible in the dry run (counts only; no method was run and no outcome seen), and planned draw:

| Stratum | Planets fresh | Planets dev half | False positives |
|---|---|---|---|
| multi | 12 of 12 | 25 of 25 | none eligible |
| small | 6 of 6 | 51 of 51 | 12 of 12 |
| mid | 1 of 1 | 23 of 23 | 24 of 33 |
| giant | 21 of 21 | 39 of 126 | 60 of 94 |
| oversize | none eligible | 1 of 1 | 6 of 6 |
| **total** | **40** | **139** | **102** |

281 stars. Left after the draw: 87 development-half giant planets, 34 giant and 9 mid false positives.

- **Giants (single group).** 60 giant planets (21 fresh) against 66 giant-or-oversize false positives. Set B's search
  mode kept 0 of 78 planets, so nearly all 60 are there to gain; a gain of 6 with none lost is p about 0.03 (exact sign
  test). 66 false positives: none let through means under 5.5% (95%); any let through is reported with the count and
  its range, never as "no change".
- **Small planets (single group).** 57 (only 6 fresh). A rate near 50% on 57 has a 95% Wilson range of about 37 to
  63%. The *not settled* count is reported on its own line.
- **Multi group.** 37 planets (12 fresh), almost all small by listed size (34 small, 2 mid, 1 giant in a dry run; the
  exact split depends on the seeded TOI choice), about 32 of them not the deepest signal on their star. The paired grade counts the chosen planets kept and, separately, the star's other
  listed signals kept. No false positives: Peel's false-alarm check stays the scorecard's upside-down light curves.
- The real comparison is **paired**: the same stars on the release before and the release with the change, counting
  stars that flip.

What it cannot say: periods of 0.5 to 100 days only; only one fresh mid-sized planet; most small and multi planets are
from the development half; the groups follow the stars that were left, not the real sky.

## Keeping it blind

- `scripts/draw.py` writes `data/sample.csv` (blind id, TIC, TOI period, epoch, duration, depth). It carries **no TOI
  number, no disposition, no label, no stratum, no group, no source and no other signals**.
- The **answer key** (blind id, TIC, TOI, disposition, label, stratum, size, source, other signals on the star, tags,
  random salt) is written only to `/mnt/project-files/blind-test/FBS-D/sealed/`, read-only. Its SHA-256 is in
  `prereg/HASHES.txt` and `docs/blind_tests/SEALS.csv` before anyone runs the method. The frozen inputs stay in the
  project folder: they name every TOI star, and every TIC named in the repository counts as used.
- Nobody opens the key before a release's calls are saved. `scripts/score.py` is the only code that reads it.
- The thread that drew the set runs nothing on it and designs no release. A grading thread is told only that the set
  is sealed and where the sample and the grading rules are; it must not look up the stars.
- The labels are public on ExoFOP and the Exoplanet Archive. Blind here means the stars were chosen by a rule and a
  seed nobody picked, and the code that judges them cannot see the answers.

## How the set is graded (fixed; read GRADING.md)

Each **group** is graded **once per mode** (`given` and `search`, as sets B and C), by the first release whose
registered plan names it (`Groups graded: single` or `Groups graded: multi`), as a paired comparison with the release
before, on every star of the group. Every run writes a call for all 281 stars; only the named group is scored. The pass
marks and the headline mode are written down and hashed before the run. After that the group is spent. No one tunes on
it, ever.
