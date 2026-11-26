# transit-trial

A plain-language, living record of how new things get found in public astronomy data (so far an exoplanet, two eclipsing binary stars and four hidden third stars), and how you try to prove yourself wrong before telling anyone.

Each candidate is treated like a defendant: the search is the accusation, and the falsification tests are the trial. Most candidates are "convicted" of being something other than a planet. The ones that survive earn the right to be called a **planet candidate**, which is still not a planet.

The first case is **[TIC 38699429.01](cases/TIC38699429/)**, a possible sub-Neptune in the habitable zone of a small red dwarf 190 light-years away, found in NASA TESS data in November 2026. The second planet search (run 2: 3,821 red dwarfs with 10-19 TESS sectors) found no surviving candidate; its one lead, **[TIC 278139343](cases/TIC278139343/)**, was convicted as a background eclipsing binary 23" away. The other six are star cases, not planets; see [Stellar cases](#stellar-cases-eclipsing-binaries-and-hidden-third-stars) below.

No new telescopes were used. Everything here comes from public archives (mainly MAST, Gaia, ExoFOP and NASA ADS), and the analysis was done with an AI assistant (Claude, by Anthropic).

**Website:** the same material as an illustrated site, with an interactive transit demo and a page per case, is generated from this repo by [`site/`](site/README.md) and published with GitHub Pages.

**Start here:** the [process guide](docs/PROCESS_GUIDE.md) is the step-by-step method, merged from every run's notes. AI helpers follow [AGENTS.md](AGENTS.md). Which model suits which task: [docs/MODELS.md](docs/MODELS.md) (provisional).

---

## How a transiting planet is found, in five steps

### 1. Search: look for a star that dims on a schedule

When a planet passes in front of its star (a **transit**), it blocks a tiny bit of light. The fraction blocked is roughly (planet size ÷ star size)². Earth in front of the Sun blocks 0.008%. The same Earth in front of a red dwarf a fifth the Sun's size blocks 25 times more, which is why small red dwarfs are good hunting grounds.

NASA's **TESS** satellite photographs most of the sky in 27-day blocks called **sectors**, and keeps coming back to the patches around the poles of its orbit. Each star's brightness over time is a **light curve**.

The search, for each star:

1. Clean the light curve and smooth out slow wiggles (starspots, instrument drift).
2. Try about 100,000 possible orbital periods. For each one, fold the data on top of itself and ask: "does a short box-shaped dip fit better than a flat line?"
3. Keep the periods where the answer is a loud yes.

A **sanity check** comes before trusting any of it: the search must re-find planets that are already known in the same stars. Ours recovered 52 of 58 (90%).

### 2. Vetting: throw out the obvious impostors

Most dips are not planets. Automatic screens remove signals that look like:

- **Starspots:** the star's own rotation at the same period.
- **Eclipsing binaries:** two stars orbiting each other. They give alternating deep/shallow dips (odd ≠ even), a second dip at half-phase, or a V shape instead of a flat bottom.
- **Flukes:** a "signal" carried by one or two bad data points, or missing from whole seasons.

### 3. Falsification: try hard to kill what's left

This is the core of the project. Each test is designed so that a specific non-planet explanation would *fail* it.

| Question | Test | What failure would look like |
| --- | --- | --- |
| Is the dip on the right star? | Model every nearby star in the actual camera pixels (TESS pixels are 21 arcseconds wide, so neighbours blend in) | The dip lines up with a neighbour |
| Is the star the size we think? | The transit's shape gives the star's density; compare with the catalogue | Densities disagree, pointing to a different host |
| Does it predict the future? | Fix the timing on old data, then check newer data the search never saw | Dips missing or late |
| Is it the instrument? | Flip the data upside down and search again. Noise makes bumps as often as dips, so a real dip should have no equally strong "bump" twin | Flipped data gives an equally strong signal |
| Is it already known? | Check ExoFOP, NASA Exoplanet Archive, NASA's own detections (TCEs), the literature (ADS), SIMBAD. Since case 2 the TCE check runs first, and SPOC's own centroid offset is read when a TCE exists | Someone already reported it |
| Hidden companion star? | Gaia's measure of how "wobbly" the star looks (RUWE) | High RUWE or a listed binary |

A candidate that passes all of these is a strong **planet candidate**. It is still not confirmed, because some explanations can only be ruled out with new observations.

### 4. Confirmation (needs telescopes we don't have)

- **High-resolution imaging** to rule out a companion star too close for Gaia to separate.
- **Ground-based transits** in different colours. A planet blocks the same fraction at every wavelength; a blended binary usually doesn't.
- **Radial velocity:** measure the star wobbling as the planet tugs it. This gives the planet's mass and is what turns a candidate into a planet.

### 5. Submission: the rules for reporting a candidate

This turned out to be the least obvious part.

- **ExoFOP CTOI list.** ExoFOP is the community board that follow-up observers use to choose targets. A non-NASA candidate is a **CTOI** (Community TESS Object of Interest). As of 25 Nov 2026, ExoFOP's guidelines (exofop.ipac.caltech.edu/tess/candidate_help.php) say a CTOI must already be **published in a refereed journal**, the paper URL is a required field, and upload access needs a separate approval.
- **AAS Research Notes (RNAAS)** won't do it for this kind of work: RNAAS no longer accepts notes that use open data and standard tools to find TESS or Kepler transit candidates.
- **TFOP (the TESS Follow-up Observing Program)** coordinates the professional follow-up. Its working groups pick up TOIs and CTOIs; they don't take candidates by email from the public as a matter of routine, and their data have their own sharing rules.
- **Naming.** A candidate is called `.01` (TIC 38699429.01). The letter "b" is only used once a planet is confirmed in a refereed paper.

So the realistic routes for an amateur-found candidate are: (1) contact the ExoFOP/TESS team and ask, (2) bring in a professional collaborator, or (3) write a refereed paper, disclosing the AI use.

---

## Stellar cases: eclipsing binaries and hidden third stars

The same trial approach works for stars. Six star cases were found in November 2026 and re-tested on 26 Nov 2026 with every lesson from the planet work ([re-test report](searches/stellar-retest-2026-11-26/REPORT.md)).

### What they are

- An **eclipsing binary** is two stars orbiting each other, lined up so that each passes in front of the other. The light dips twice per orbit. The dips are usually much deeper than a planet's, and there is a second dip half an orbit later.
- A **hidden third star** shows up in eclipse timing. If a third star circles an eclipsing pair, the pair moves towards and away from us, so its light takes a little more or less time to arrive, and the third star's gravity also tugs the orbit. The eclipses then come early, then late, then early again, by minutes to hours. This is called an **eclipse timing variation (ETV)**.

### How a star case is tried

| Question | Test | What failure would look like |
| --- | --- | --- |
| Is the eclipse on the right star? | Difference images in every sector; every Gaia star within 100" tested as the source | The missing light comes from a neighbour |
| Could a faint neighbour do it? | A star can't lose more light than it has: anything fainter than −2.5 log₁₀(depth) magnitudes is ruled out; every brighter one is tested | A bright-enough neighbour fits as well as the target |
| Do the stars match the eclipses? | Temperatures, distance and brightness from Gaia and 2MASS vs star sizes from a two-star eclipse fit | Predicted and measured brightness disagree |
| Could noise or starspots fake the timing wobble? | Copy the star's own eclipse into its own light curve at quiet times and measure the "wobble" (12 times); the real one must be at least 5× the largest | Real wobble within reach of the fakes |
| Does the method find a wobble that is really there? | Hide the best-fit wobble (full, half, quarter size) and recover it | Missed, or the wrong period comes back |
| Is it a turning orbit instead? | Primary and secondary eclipses: a third star shifts both the same way, a turning oval orbit shifts them oppositely | They move in opposite directions |
| Is it physically possible? | Third-star mass from the wobble vs the system's brightness; size of the direct-gravity effect | Impossible masses (then the light-travel model alone is wrong) |
| Already known? | ADS, SIMBAD, VSX, VizieR, NASA's TCE lists, TOI and CTOI lists; Gaia's own orbit and acceleration solutions | Someone reported it |

### Status of the star cases

| Case | What | Status after re-test (26 Nov 2026) |
| --- | --- | --- |
| [TIC 53820968](cases/TIC53820968/) | New eclipsing binary, 4.99 d, two Sun-like stars | Survives every test. NASA's own pipeline independently points at it. VSX draft ready |
| [TIC 64143368](cases/TIC64143368/) | New eclipsing binary, 6.62 d, deep eclipses | Survives. Caveat: possible companion closer than 1" |
| [TIC 300560295](cases/TIC300560295/) | Third star, ~6-year orbit | Survives, strong. Gaia also sees it |
| [TIC 167208380](cases/TIC167208380/) (EBLM J0629-67) | Third star tugging a pair by up to 2 hours; orbit tilting | Survives. The most unusual; likely a tight triple |
| [TIC 55369219](cases/TIC55369219/) (HD 34001) | Third star, 623-day orbit | Survives, strong. Gaia also sees it |
| [TIC 167304040](cases/TIC167304040/) | Slow common timing drift | Survives only as a lead: drift is real, orbit unknown, no independent support |

None of the six has been submitted anywhere. Next steps: a check against Gaia DR4 on 2 Dec 2026 (most useful for HD 34001), and full gravity models of the triples.

---

## Repository layout

```
README.md                  this file
AGENTS.md                  rules for AI helpers (CLAUDE.md points to it)
docs/                      PROCESS_GUIDE.md, MODELS.md, data-cache.md, verdicts.md
calibration/               frozen cutoff files (*_vN.yaml) and REGISTRY.csv (append-only)
tools/                     shared code: gates.py, frozen.py, provenance.py, lccache.py, verdicts.py
tests/                     known-answer stars, go-red, canaries, stability, frozen-cutoff checks (pytest)
requirements.lock          hash-pinned packages: pip install --require-hashes -r requirements.lock
site/                      the website generator: build.py, templates, content, tests (see site/README.md)
searches/                  code and data for searches that produced several cases (see searches/README.md)
  eb-search-2026-11-24/          eclipsing-binary search + VSX drafts
  third-body-search-2026-11-24/  eclipse-timing search for third stars
  stellar-retest-2026-11-26/     re-test of all six star cases: REPORT.md, PROCESS_NOTES.md, scripts, data, figures
cases/
  TIC53820968/ TIC64143368/        eclipsing binaries: REPORT.md + figures
  TIC300560295/ TIC167208380/
  TIC55369219/ TIC167304040/       hidden-third-star candidates: REPORT.md + figures
  TIC38699429/             first (planet) case
    REPORT.md              the full write-up, in plain language
    CTOI_TIC38699429_draft.md   values ready for the ExoFOP form, once allowed
    scripts/               the Python used for search, vetting and fitting
    data/                  small result files (see data/README.md)
    figures/               light-curve plots for each candidate examined
    falsify/               independent falsification pass: REPORT.md, scripts, data, figures
    paper/                 paper draft (PDF + LaTeX), new tests, PROCESS_NOTES.md, numbers.md
  TIC278139343/            search run 2 (a clean negative) and its one lead, convicted
    REPORT.md              the full write-up, in plain language
    PROCESS_NOTES.md       every gate, threshold and process change since case 1
    scripts/ data/ figures/
```

New cases go in `cases/<TIC id>/`. A planet case keeps its own scripts and data; a star case has a REPORT.md and figures and links to the search folder that holds the code. A case is never deleted when it fails: the killed ones are the best teaching material.

## Status of TIC 38699429.01

| Step | Status |
| --- | --- |
| Search | Done (4,028 red dwarfs, Nov 2026) |
| Vetting | Passed |
| Falsification, round 1 | Passed every test we could run, plus TRICERATOPS, archival photos and a second-planet search |
| Falsification, round 2 (independent) | Passed all seven attacks, see [`falsify/REPORT.md`](cases/TIC38699429/falsify/REPORT.md) |
| Round 3 (tests from a published amateur paper and from professional astronomers' advice) | Passed. LEO-Vetter, own stellar density, companion-host refits, make-every-test-fail injections, rebuilt search null. See [`paper/`](cases/TIC38699429/paper/) |
| Paper | Draft written 26 Nov 2026 ([PDF](cases/TIC38699429/paper/TIC38699429_paper.pdf)); not submitted |
| Gaia DR4 check | Scheduled for 2 Dec 2026, the day Gaia's next data release comes out |
| Confirmation | Needs new telescope time |
| Submission | Blocked: ExoFOP requires a refereed paper first |

## How likely is it to be a false alarm?

Two numbers appear in this case, and they answer different questions, so they don't conflict.

- **Under 1%:** the chance that the object is *not planet-sized at all* (an eclipsing pair of stars, a brown dwarf, a grazing star). Every one of those scenarios fails at least one test at 4.7 sigma or better. This is reasoned from the tests in [`falsify/REPORT.md`](cases/TIC38699429/falsify/REPORT.md), not from a formal tool.
- **About 7%:** what the standard false-positive calculator, TRICERATOPS, leaves after removing the nearby-star scenarios our pixel tests rule out. Nearly all of that 7% is *"a planet orbiting an unseen companion star"*. That would still be a planet, just around a different star in the pair, and somewhat bigger (up to about 5 Earth radii). TRICERATOPS's raw output, before that removal, is 17 to 19%.

So the honest summary is: very unlikely to be a non-planet, with a few-percent chance that it orbits a hidden companion rather than the red dwarf itself. Only sharp imaging from a big telescope can settle that.

## Safeguards against fooling ourselves

Ideas borrowed from another public project (github.com/thekni8/exoplanet-hunter), kept small:

- **Frozen cutoffs.** Every pass/fail cutoff is in a numbered file in `calibration/` with its fingerprint in `REGISTRY.csv`. A test fails if a used file is ever edited; changes become a new version.
- **Known-answer stars.** The gate code must reproduce what really happened on 15 real run-2 stars, pass TIC 38699429.01, and catch two known false positives that the old period check let through ([tests/expected_values.json](tests/expected_values.json)).
- **Every rule must matter.** Each gate is made to fail once, and each is switched off in turn to check that some test notices (mutation canaries).
- **Stability.** Tiny nudges to the inputs don't change a verdict, and the same input always gives the same result.
- **"Unmeasured" is not a pass.** Timeouts, outages and missing values block a candidate instead of waving it through.
- **Provenance.** Each run saves which code, data, cutoffs, packages and AI model produced it.
- **Pinned packages.** `requirements.lock` fixes every package version and its fingerprint; it was checked by a clean install that then passed all tests.

Run `pytest tests` (51 checks) before trusting any change.

## Optimizations

- **Shared download cache** (`lccache`, [docs/data-cache.md](docs/data-cache.md)). Each star's data is downloaded once. Star look-ups and the TOI/CTOI/TCE lists are shared between threads (for example, the TOI list takes 0.2 s from the cache instead of 37 s).
- **Shared verdicts table** ([docs/verdicts.md](docs/verdicts.md)). Every test on every star is written down once, so no search repeats work and old conclusions can be checked against new cutoffs.
- **Storage cap.** The project has 10 GB of shared storage. Bulk data (light curves, image cutouts) stays on each machine's own disk; only small look-ups are shared (cap 0.5 GB), and nothing over 5 MB goes in this repo.
- **Proposed shared toolkit.** Each run so far wrote its own search, pixel and fit scripts. The plan is one module per job in `tools/` (search, pixels, transit fit, null run, injections), all reading the same calibration files and tested the same way. The periodic gates are the first module moved (`tools/gates.py`).

## Known issues

- Run 2's search was blind above about 28 days on stars with short observing seasons (it found 12 of 24 known TOIs). Fixes are listed in the [process guide](docs/PROCESS_GUIDE.md#known-issues-to-fix-in-the-shared-toolkit).
- The single-dip search finds only about 1 in 3 Saturn-sized single transits, and almost none below 0.2% depth.
- The gates reject about a third of real known planets (run 3: 45 of 69 pass).

## Notes

- No credentials are stored here. Scripts that query NASA ADS read a token from the environment; never commit one.
- Large raw files (TESS light curves and image cut-outs) are not committed. Each case's `data/README.md` says how to download them again.
