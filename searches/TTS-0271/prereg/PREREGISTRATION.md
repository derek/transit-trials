# Fresh blind set F (Kepler): confirmed Kepler planets and Kepler false positives, with the development half drawn first

Written 9 Dec 2026 (PT: evening of 8 Dec), before any star was drawn. Sets A to E drew from TESS's own TOI list, and that
list is used up: no never-named confirmed planet is left, and about 25 new ones arrive a month. The Kepler mission's
table of "Kepler objects of interest" (KOIs) is a much larger pool of answers settled by other people: 2,748
confirmed planets and 4,839 false positives. DIPLO cannot read Kepler light curves yet (its roadmap item
[Kepler and K2](https://github.com/derek/diplo/blob/main/docs/ideas/kepler-and-k2.md) says a sealed split must be drawn
first), so this set is drawn **before any Kepler work**, and nothing is run on it. The random draw uses a seed taken
from the SHA-256 hash of this file; any change after the draw goes in `DEVIATIONS.md` with a date and a reason.

## Questions

Set F is for the Kepler release and for anything later that reads Kepler data. A plan registered before a run names the
group and the question. Reusable grading applies from the start (ten grades per group and mode,
[tools/blind_budget.py](../../../tools/blind_budget.py), per-star results sealed).

1. **Group `giant`** (planets 8 to 22.4 Earth radii; false positives with a listed size over 8). Does the search keep the
   confirmed giants and still reject the eclipsing pairs?
2. **Group `small`** (planets and false positives under 8 Earth radii). Does it find and keep small planets?
3. **Group `multi`** (a planet on a star with two or more KOIs, the weakest preferred). Does it keep the weaker planets?

## What the answers are

The answer is the Kepler team's own disposition in the NASA Exoplanet Archive's `cumulative` table (fetched on the date
in `fetched_utc.txt`): `CONFIRMED` is a planet (a confirmed planet, which is not a claim of ours), `FALSE POSITIVE` is
a false positive. `CANDIDATE` rows are not used. A false positive carries the archive's own reason flags: not
transit-like (`nt`), a stellar eclipse (`ss`) or ephemeris match to another object (`ec`), and a centroid offset
(`co`). The key keeps them so a grade can report "of the eclipsing pairs, how many were rejected".

## Rules for the stars (fixed before the draw)

```yaml
set: FBS-F
inputs:
  koi.csv: e09d5e343d9bfec79ebc5f1a1f61a493e2ea4c8dcd701fb8b610d96f5c66a85f
  pscomppars.csv: e023dd83f2e424331528e72ba0fab8094db9c5e2478cca8ef560d912588216c3
  toi_nasa.csv: 649f62dda3d419da529b183cf6dca08eb2b963bdb9c70e258b777e628a3b13ce
  excluded.json: d03ecd302cdc48ad457a2b5f8c7ed7e7fe6b128c9abe93309455672b827fb923
pool:
  planet: CONFIRMED
  false_positive: FALSE POSITIVE
  period_days: [0.5, 400]
  model_snr_min: 10
  needs: [koi_time0bk, koi_duration]
  one_koi_per_star: true          # multi stars: the KOI with the lowest model SNR (the weaker signal)
  drop_stars_in_both_classes: true
  excluded: excluded.json          # 342 Kepler stars the project named (see build_inputs.py) or a TESS TOI / used TESS star
strata:                            # by listed planet radius (koi_prad), planets on multi stars are `multi` first
  multi: {koi_count_min: 2}
  small: {radius_earth_max: 4}
  mid: {radius_earth_max: 8}
  giant: {radius_earth_max: 22.4}
  oversize: {radius_earth_min: 22.4}   # false positives only in practice
groups: {giant: [giant, oversize], small: [small, mid], multi: [multi]}
order: dev half first (seeded), then the sealed set from what is left, then the reserve is everything not drawn
dev_half:   {planet: {multi: 25, small: 25, mid: 20, giant: 5}, false_positive: {small: 25, mid: 15, giant: 20, oversize: 20}}
sealed_set: {planet: {multi: 60, small: 70, mid: 50, giant: 40}, false_positive: {small: 60, mid: 40, giant: 60, oversize: 40}}
```

**Revised before the draw, 9 Dec 2026.** A dry run of the counts (no label, no key, nothing written) showed only 23 giant
planets in the pool (most big Kepler planets are named in the project or are TESS TOIs), so the development half takes 5 of
them and the sealed set the rest. The giant group of this set has too few planets to show anything but a large change;
its false positives are plentiful.

A stratum with too few stars gives all it has and the shortfall is written to `draw.json`; no rule is changed to fill it.

**The development half** is open: the thread that builds the Kepler reader uses it to build, test and tune. It is kept
in the project folder (`blind-test/FBS-F/dev/`), never in the repository. **The sealed set** has its answer key sealed in
`blind-test/FBS-F/sealed/`, never opened except by its `score.py`. **The reserve** is every pool star not drawn
(counts in `draw.json`): it is the supply for later sets and is never read. Because only star ids are used to make the
exclusion list, no label was seen before the draw.

## Why the pool is clean

- DIPLO's gates were designed on TESS data. Kepler is a different instrument and the project has run no transit search
  or vetting test on Kepler light curves. The one earlier Kepler look, TTS-0050, was a second look at TESS survivors:
  its stars, the exomoon target list and the dust-size samples are excluded by name.
- Every Kepler host that is also a TESS TOI or a used TESS star is excluded, through the NASA table's TIC ids.
- **Limit.** A Kepler-field star that a TESS hunt searched, and that the NASA table gives no TIC id for (most false
  positives), is not excluded: the two instruments share the sky, but nothing was set from such a star. Reported, not
  hidden.
- Whole-catalogue tables (the Gaia companion-catalogue test TTS-0267 and the TOI answer-key tables) name most confirmed
  Kepler hosts, but no Kepler light curve was looked at there. They are not counted as use.
- The old public answers are not secret: Kepler's results are in the literature. The key's value is that nothing about
  it was used to build or tune DIPLO, and the sealed stars are never read until a group retires.
