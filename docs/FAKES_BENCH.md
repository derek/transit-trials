# Fresh fakes bench: new fake planets in new stars for every release

**In plain words.** Real stars with a known answer are scarce: after sealed set D there is no never-used confirmed
planet left ([BLIND_TESTS.md](BLIND_TESTS.md)). Stars to plant a fake planet in are not scarce at all. So every time
the DIPLO version this project runs changes, this bench draws stars nothing in the repository names, plants one
realistic fake planet in half of them, turns the other half upside down (dips become bumps, so any "find" is noise),
and runs the release before and the release after on exactly the same stars and fakes. Because the stars are new each
time, nothing can be tuned to them, and the bench never runs out. Started 7 Dec 2026 (Derek, decision card in thread
"Find more blind test stars"). Code: [`tools/fakes_bench.py`](../tools/fakes_bench.py), tests:
[`tests/test_fakes_bench.py`](../tests/test_fakes_bench.py), workflow: `.github/workflows/fakes-bench.yml`.

## What it reports

| Line | What it says |
| --- | --- |
| Fakes found | fake planets the search finds at the planted period, with a 95% range |
| Fakes found and kept | those that also pass every gate |
| False alarms | signals passing every gate on upside-down stars, and on how many stars |
| Flipped | fakes gained and lost between the two releases on stars both measured, with an exact sign test |
| Not measured | stars a release could not read; never a find, a pass or a clean star |

If more than a fifth of the fake hosts were not measured in either line, the whole report is *not measured*.

## How it runs

- **By itself**, whenever the DIPLO pin in `requirements.lock` moves on main: the commit before the pin bump against
  the commit with it, each with its own pinned DIPLO, tools and cutoff files. 100 fakes and 100 upside-down stars,
  about 25 minutes on eight GitHub runners. The table is on the run's summary page and in its `fakes-bench-report`
  artifact.
- **By hand** (Actions tab, "Fresh fakes bench"), to look at a science change before it ships: give a label, two
  Transit Trials commits, and optionally a derek/diplo branch and draft cutoff files for the "after" line.
- The stars come from the label alone (its SHA-256 seeds the draw), so nobody picks them, and the same label always
  gives the same stars. The fake for a star depends only on the label and the star, so both lines get the same fake.
- Stars: at least two TESS-SPOC full-frame sectors, main-sequence, TESS magnitude 9 to 13.5, not named anywhere in
  the repository and not on NASA's TOI or community lists (the star rules of the monthly
  [fresh-star scorecard](FRESH_SCORECARD.md)). Fakes: the deep scorecard's realistic generator (1 to 4 Earth radii,
  1 to 50 days, limb-darkened, some grazing); small and grazing ones are meant to be missed.

## What it is for, and what it cannot do

- **Report only.** It blocks no release and is not part of the never-get-worse baseline. A drop outside the 95%
  ranges, or a sign test under 0.05, is told to Derek and has to be explained by the next science change.
- It tests **finding and keeping a planet-shaped dip** and **raising false alarms on noise**. It cannot test telling
  a planet from a real impostor (an eclipsing pair, a blended neighbour): that still needs the sealed sets of real
  confirmed planets and false positives, which reusable grading now stretches.
- With 100 fakes a range is about plus or minus 10 percentage points, so one run only shows a large change. The runs
  add up: each release adds 100 new fakes on new stars.
- The used-star check is the repository only (a GitHub runner cannot read the project folder), so a star that only a
  bulk hunt looked at can be drawn. No setting was ever chosen on such a star.
- Never design a fix by looking at which fakes a run missed on its stars and then "re-testing" on the same label:
  the next label gives new stars.

## Fakes planted under a strong signal (Peel exam step 1b, 9 Dec 2026)
A plain draw uses quiet stars, where Peel (stronger signals taken out before a weaker one is judged) changes nothing.
So `draw-multi` plants `--reps` fakes on each of the deep scorecard's multi-planet stars (`tests/data/multi_planet_tois.csv`),
under their real signals, plus one upside-down copy of each star. A fake's period is redrawn (up to 20 times) if it lies
within 1% of a known period or of an n/m ratio (n, m up to 5) of it. The report adds how many real signals each line
keeps on the same stars. Dispatch with `multi_reps`, `after_diplo_ref`, `after_cal_files` (the new cutoff file) and
`diplo_ref_both_lines: true`, so the two lines differ only by the cutoff file. Design and pass marks, written before
any run: `peel/fakes-under-strong-design.md` in the project files. Not fresh stars: it can show a gain, never a leak-free one.
