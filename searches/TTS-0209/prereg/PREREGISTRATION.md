# Fresh blind set C: real planets and false positives on restless stars, for grading DIPLO 0.9

Written 6 Dec 2026, before any star was drawn. DIPLO 0.9 (small dips on restless stars) failed on fresh blind set A
([TTS-0195](../../TTS-0195/README.md)), which is now spent, and is being redesigned. Set C grades the redesigned 0.9
once. The random draw uses a seed taken from the SHA-256 hash of this file, so nothing in it can change after the draw
without changing the stars. Any change after the draw goes in `DEVIATIONS.md` with a date and a reason.

## Question

Does the redesigned 0.9 keep more real planets on restless stars (stars whose light wanders slowly by a lot), without
letting more false positives through, and without moving anything on quiet stars? It is not used to design 0.9: the
thread that drew it designs nothing, and the 0.9 thread never sees the stars before its grade.

## Rules for the stars (fixed before the draw)

```yaml
set: FBS-C
inputs:
  toi.pkl: d9d1f16ddd90c33b9ae15b47775fea81406c6b5efedc00685d3ee9ceaca648c8
  used.json: 89fe36702c9a133b6776835f9b4be50194b06689e8d1aa0936be52a97340bee6
  sectors.json: b47bc0a5c6554991a79e7bd07ed001353c90aad437599ca46bc20a6039b33410
  pscomppars.csv: df1dd53f3fb92e58872a36b2c2277be3a301b992fb43b05a1fb85a778e39c19b
  wander.csv: bf96d8171cf9dacc789b396e41c743586dbdb7216144cd81d6f99eda69283105
toi_pool:
  planet: [CP, KP]
  planet_archive_period_tol: 0.01
  false_positive: [FP]
  period_days: [0.5, 100]
  radius_earth_max: 30
star_pool:
  spoc_ffi_sectors_min: 2
dev_half: {include: true, classes: [planet]}
strata:
  restless: {wander_ppm_min: 925.8}
strata_order: [restless, restless_dev, quiet]
quotas:
  planet:         {restless: all, restless_dev: all, quiet: 15}
  false_positive: {restless: all, restless_dev: 0, quiet: 15}
```

A star is eligible if it carries a settled TOI from the TESS team's list: planets are CP or KP **and** in the NASA
Exoplanet Archive's confirmed-planet table for the same star at the TOI period (within 1%); false positives are TFOPWG
FP; the same disposition in the frozen live list; a period of 0.5 to 100 days with epoch and duration listed; a listed
planet size under 30 Earth radii; at least two TESS-SPOC full-frame sectors (the light curves DIPLO 0.9 reads); and the
star has **never been used** (below). Pools as in sets A and B: the held-out half of the TTS-0011 TOI answer key and
TOIs settled after that key was built.

### Two changes from sets A and B, because the supply ran out

A dry run found only **7 never-used restless confirmed planets** (45 never-used confirmed planets in all; sets A and B
took the rest). Seven cannot show a change: even if 0.9 newly kept all of them, the sign test would not reach p = 0.05
unless 6 or more flipped with none lost. So:

1. **Stars with more than one TOI are allowed** (sets A and B left them out). One TOI per star is chosen with the
   seeded random generator (sorted by TOI number). Other planets' dips stay in the light curve, as in any hunt. The key
   records how many TOIs the star has (`n_toi_on_star`), so a grade can be read with and without them.
2. **Planets from the development half of the TTS-0011 answer key** are added as their own stratum, `restless_dev`
   (`dev_half` above; Derek's choice, 6 Dec 2026). Those stars were used once, in November 2026, to design the
   Gaia-catalogue vetting gates (RUWE, radial-velocity scatter, eclipsing neighbours). Their TESS light curves were
   never used to choose a cleaning, a cutoff or a setting, and none is in a scorecard, Trackway, known-answer list,
   the TTS-0055 small answer key or any later hunt (the never-used rules below still apply to them). Only planets are
   taken from it; every false positive is from the fresh pool. **Fresh and development-half planets are always
   reported apart**, and the headline names which one it is.

### Restless

`scripts/wander.py` (the same code as set A) measures **wander_ppm** from each eligible star's TESS-SPOC full-frame
light: per sector, 6-hour bin means, their robust spread, minus what white noise alone gives, median over sectors. It
reads no label. **Restless means wander_ppm of 925.8 or more**: set A's cutoff, fixed here as a number so that
"restless" means the same thing it meant when 0.9 failed. Any star size and any transit length can be restless (set A
put big stars and long transits elsewhere first); the key tags `big_star` (radius 1.5 Suns or more, or log g under
4.1) and `long_transit` (5 hours or more). A star without a usable light curve is not measured and is never drawn as
quiet. `quiet` stars (wander under 925.8 ppm) are the control: 0.9 should move nothing there.

The wander values were measured for every eligible star before this file was written (`wander.csv`, hash above).
Their spread was seen (counts per class above and below the cutoff); no method was run and no outcome was seen.

### Never used: what is excluded

A star is dropped if its TIC number appears in any of (`used.json`, counts per source in `data/draw.json`):

- the verdicts table, every run except the TOI answer-key study and its Gaia-only run;
- every tracked file of `derek/transit-trials` and `derek/diplo` today (sets A and B's samples TTS-0195 and TTS-0199,
  the scorecards, known answers, Trackway sets, the 0.8 and 0.9 benches);
- set A's and set B's whole exclusion lists;
- every TIC named in **every** project-file folder (set B scanned 16 named folders; set C scans all 80, including the
  0.9 thread's restless bench in `diplo-0.9`), except `shared-data` (catalogue copies and the shared cache) and
  `uploads`, sealed keys, set A's label-free wander table, and seven whole-catalogue copies that name every TOI star
  (two NASA TOI list copies, two NASA Exoplanet Archive copies, and the TTS-0011 answer-key study's own key and
  measurement tables). Those are listed in `scripts/build_inputs.py`. Listing a star in a catalogue copy is not using
  it (the same exception sets A and B make).

### Draw

Inside each class (planet, false positive) and stratum, in `strata_order`, planets first, stars are sorted by TIC and
drawn without replacement with numpy `default_rng(seed)`, seed = the first 16 hex digits of this file's SHA-256 as an
integer. `all` takes every eligible star. If a stratum has fewer stars than its quota, all are taken and the shortfall
is recorded in `data/draw.json`; nothing is topped up from another stratum. Then all stars are shuffled together and
given blind ids **FB3-001 upward**. What is left is recorded as counts only.

## Size, and what it can show

Expected from the dry run: **47 restless planets** (7 fresh, 40 development half), **31 restless false positives**,
and a quiet control of 15 planets and 15 false positives: 108 stars.

- Set A's grade had 0.9's predecessor keeping 12 of 25 restless planets, so roughly half of the 47 are there to gain.
  A gain of 6 with none lost is p about 0.03 (exact sign test); 5 with none lost is about 0.06. 8 gained and 1 lost is
  about 0.04.
- A rate near 50% on 47 planets has a 95% Wilson range of about 36 to 64%.
- 31 restless false positives: none let through means under 10% (3/31). One or two let through is reported with the
  exact count and range, never as "no change".
- Fresh restless planets alone (7): reported, never a headline; any fraction from them is shown with its range.
- Quiet control (15 + 15): any star that flips there is reported; it means the change reaches stars it was not meant
  for.

The real comparison is **paired**: the same stars on 0.9's predecessor and on 0.9, counting stars that flip.

## Keeping it blind

- `scripts/draw.py` writes `data/sample.csv` (blind id, TIC, TOI period, epoch, duration, depth). It carries **no TOI
  number, no disposition, no label, no stratum, no source and no wander value**.
- The **answer key** (blind id, TIC, TOI, disposition, label, stratum, source, wander, tags, random salt) is written
  only to `/mnt/project-files/blind-test/FBS-C/sealed/`, read-only. Its SHA-256 is in `prereg/HASHES.txt` and
  `docs/blind_tests/SEALS.csv` before anyone runs the method. The frozen inputs stay in the project folder: they name
  every TOI star, and every TIC named in the repository counts as used.
- Nobody opens the key before 0.9's calls are saved. `scripts/score.py` is the only code that reads it.
- The thread that drew the set runs nothing on it and designs no release. The 0.9 thread is told only that the set is
  sealed and where the sample and the grading rules are; it must not look up the stars.
- The labels are public on ExoFOP and the Exoplanet Archive. Blind here means the stars were chosen by a rule and a
  seed nobody picked, and the code that judges them cannot see the answers.

## How the set is graded (fixed; read GRADING.md)

Graded **once**, for 0.9, in each of two modes (`given` and `search`, as set B), as a paired comparison with the
release before 0.9, on all stars. The pass marks and the headline mode are written down and hashed before the run.
After that the set is spent. No one tunes on it, ever.
