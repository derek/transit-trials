# Transit Trials

**Live site: https://derek.io/transit-trials/**

Transit Trials is a plain-language record of searching public astronomy data for new things, and then testing each find as hard as we can before believing it. So far that has produced one vetted planet candidate, one single-transit candidate, two new eclipsing binary stars and four stars with hidden companions, along with several searches that found nothing new and are reported as such.

Every signal starts as a suspect. Most turn out to be something other than a planet: two stars eclipsing each other, a dimming neighbour, an instrument glitch. A signal that passes every test we can run is called a **candidate**, which is still not a confirmed planet.

The strongest case is **[TIC 38699429.01](cases/TTC-0007/)**, a possible sub-Neptune in the habitable zone of a small red dwarf 190 light-years away, found in NASA TESS data in November 2026. Planet search run 2 (3,821 red dwarfs with 10-19 TESS sectors) found no surviving candidate; its one lead, **[TIC 278139343](cases/TTC-0016/)**, turned out to be a background eclipsing binary 23" away. The star cases are described under [Stellar cases](#stellar-cases-eclipsing-binaries-and-hidden-third-stars) below.

No new telescopes were used. Everything here comes from public archives (mainly MAST, Gaia, ExoFOP and NASA ADS), and the analysis was done with an AI assistant (Claude, by Anthropic).

> **AI agents do the work, and nothing here is confirmed.** Claude agents run the searches, tests and write-ups, with Derek directing. Every find on this page is a candidate or a lead, not a confirmed planet or star system: confirmation needs a refereed paper or a professional team, and none of these finds has one yet.

**Website:** the same material as an illustrated site, with interactive transit demos and a page per case, is at **https://derek.io/transit-trials/**. It is generated from this repo by [`site/`](site/README.md) and published with GitHub Pages.

> **This repository and the site are both public.** Anything committed here can be read by anyone. Don't commit unpublished material you'd want to keep private, such as a draft paper or a submission before it is sent.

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

So the realistic routes for an amateur-found candidate are: (1) contact the ExoFOP/TESS team and ask, (2) bring in a professional collaborator, or (3) a refereed paper, disclosing the AI use, but only if Derek asks for one: since 27 Nov 2026 the project does not write papers on its own. The step-by-step is in [docs/SHARING.md](docs/SHARING.md).

---

## Stellar cases: eclipsing binaries and hidden third stars

The same testing approach works for stars. Six star cases were found in November 2026 and re-tested on 26 Nov 2026 with every lesson from the planet work ([re-test report](searches/TTS-0002/stellar-retest-2026-11-26/REPORT.md)).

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
| [TIC 53820968](cases/TTC-0001/) | New eclipsing binary, 4.99 d, two Sun-like stars | Survives every test. NASA's own pipeline independently points at it. VSX draft ready |
| [TIC 64143368](cases/TTC-0003/) | New eclipsing binary, 6.62 d, deep eclipses | Survives. Caveat: possible companion closer than 1" |
| [TIC 300560295](cases/TTC-0006/) | Third star, ~6-year orbit | Survives, strong. Gaia also sees it |
| [TIC 167208380](cases/TTC-0004/) (EBLM J0629-67) | Third star tugging a pair by up to 2 hours; orbit tilting | Survives. The most unusual; likely a tight triple |
| [TIC 55369219](cases/TTC-0002/) (HD 34001) | Third star, 623-day orbit | Survives, strong. Gaia also sees it |
| [TIC 167304040](cases/TTC-0005/) | Third star, ~16-year orbit (was: slow common timing drift) | Survives. Updated 27 Nov: ASAS eclipse times from 2000-2009 turned the drift into a measured 15.9-year orbit, and a GALAH spectrum weighed the inner pair (third star at least about 1 solar mass). Paper draft in the case folder, not submitted |

None of the six has been submitted anywhere. Next steps: a check against Gaia DR4 on 2 Dec 2026 (most useful for HD 34001), and full gravity models of the triples.

---

## Repository layout

```
README.md                  this file
AGENTS.md                  rules for AI helpers (CLAUDE.md points to it)
docs/                      PROCESS_GUIDE.md, TOOLKIT.md, DATA_SOURCES.md, METHOD_AUDIT.md, MODELS.md, STORAGE.md, data-cache.md, verdicts.md
reviews/                   referee-style reviews and re-checks of our own work (plain language, with their data)
calibration/               frozen cutoff files (*_vN.yaml) and REGISTRY.csv (append-only)
tools/                     shared code: gates.py, frozen.py, provenance.py, lccache.py, verdicts.py
tests/                     known-answer stars, go-red, canaries, stability, frozen-cutoff checks (pytest)
requirements.lock          hash-pinned packages: pip install --require-hashes -r requirements.lock
site/                      the website generator: build.py, templates, content, tests (see site/README.md)
searches/                  one folder per search, named after its search number (see searches/README.md)
  TTS-0001/                eclipsing-binary search + VSX drafts
  TTS-0002/                eclipse-timing search for third stars; stellar-retest-2026-11-26/ inside it re-tests all six star cases
cases/                     one folder per case, named after its case number (TTC-NNNN; the star's TIC id is in case.yaml)
  TTC-0001/ TTC-0003/      eclipsing binaries: REPORT.md + figures
  TTC-0006/ TTC-0004/
  TTC-0002/ TTC-0005/      hidden-third-star candidates: REPORT.md + figures
  TTC-0007/                Ember (TIC 38699429), the first planet case
    REPORT.md              the full write-up, in plain language
    CTOI_TIC38699429_draft.md   values ready for the ExoFOP form, once allowed
    scripts/               the Python used for search, vetting and fitting
    data/                  small result files (see data/README.md)
    figures/               light-curve plots for each candidate examined
    falsify/               independent falsification pass: REPORT.md, scripts, data, figures
    paper/                 round-3 tests, data, figure, PROCESS_NOTES.md, numbers.md (the draft text is kept outside the repo)
  TTC-0016/                TIC 278139343: search run 2 (a clean negative) and its one lead, ruled out
    REPORT.md              the full write-up, in plain language
    PROCESS_NOTES.md       every gate, threshold and process change since case 1
    scripts/ data/ figures/
```

New cases go in `cases/TTC-NNNN/` (named after the case number; searches go in `searches/TTS-NNNN/`). A planet case keeps its own scripts and data; a star case has a REPORT.md and figures and links to the search folder that holds the code. A case is never deleted when it is ruled out: those are the best teaching material.

## Status of TIC 38699429.01

| Step | Status |
| --- | --- |
| Search | Done (4,028 red dwarfs, Nov 2026) |
| Vetting | Passed |
| Falsification, round 1 | Passed every test we could run, plus TRICERATOPS, archival photos and a second-planet search |
| Falsification, round 2 (independent) | Passed all seven attacks, see [`falsify/REPORT.md`](cases/TTC-0007/falsify/REPORT.md) |
| Round 3 (tests from a published amateur paper and from professional astronomers' advice) | Passed. LEO-Vetter, own stellar density, companion-host refits, make-every-test-fail injections, rebuilt search null. See [`paper/`](cases/TTC-0007/paper/) |
| Paper | Draft written 26 Nov 2026; kept outside the public repo; not submitted |
| Gaia DR4 check | Scheduled for 2 Dec 2026, the day Gaia's next data release comes out |
| Confirmation | Needs new telescope time |
| Submission | Blocked: ExoFOP requires a refereed paper first |

## How likely is it to be a false alarm?

Two statements appear in this case, and they answer different questions.

- **Not planet-sized at all** (an eclipsing pair of stars, a brown dwarf, a grazing star): every one of those scenarios fails at least one test at 4.7 sigma or better ([`falsify/REPORT.md`](cases/TTC-0007/falsify/REPORT.md)). This is a statement about the tests, not a calculated probability, so no percentage is attached to it.
- **1.4% (range 1.1 to 1.7% over 20 runs):** the false-positive probability from the standard calculator, TRICERATOPS, on the latest fit, of which 0.5% (0.4 to 0.7%) is a nearby star. Validating needs the first number under 1.5% and the second under 0.1%, so it stays a candidate (source: [`paper/data/triceratops_20runs_2026-11-27.json`](cases/TTC-0007/paper/data/triceratops_20runs_2026-11-27.json)).

This number has moved a lot. Earlier runs gave 7.5% (after removing nearby-star scenarios by hand), 11%, 17%, 19% and 34%. They used older inputs, one or two runs each, and a version of the tool that was silently skipping its background-star scenarios; they are replaced, and kept in the record so the history is visible ([method audit, finding 3](docs/METHOD_AUDIT.md)). Two cautions apply to any such number:

- It assumes the dip is real and that the star is a typical TESS target. Our candidates are what is left after NASA's pipelines have already taken the clear planets from the same stars, so read it as optimistic.
- It cannot see a companion star too close for Gaia to separate. Only sharp imaging from a big telescope can settle that.

## Safeguards against fooling ourselves

Ideas borrowed from another public project (github.com/thekni8/exoplanet-hunter), kept small:

- **Frozen cutoffs.** Every pass/fail cutoff is in a numbered file in `calibration/` with its fingerprint in `REGISTRY.csv`. A test fails if a used file is ever edited; changes become a new version.
- **Known-answer stars.** The gate code must reproduce what really happened on 15 real run-2 stars, pass TIC 38699429.01, and catch two known false positives that the old period check let through ([tests/expected_values.json](tests/expected_values.json)).
- **Every rule must matter.** Each gate is made to fail once, and each is switched off in turn to check that some test notices (mutation canaries).
- **Stability.** Tiny nudges to the inputs don't change a verdict, and the same input always gives the same result.
- **"Unmeasured" is not a pass.** Timeouts, outages and missing values block a candidate instead of waving it through.
- **Provenance.** Each run saves which code, data, cutoffs, packages and AI model produced it.
- **Pinned packages.** `requirements.lock` fixes every package version and its fingerprint; it was checked by a clean install that then passed all tests.

Run `pytest tests` before trusting any change.

## Optimizations

- **Shared download cache** (`lccache`, [docs/data-cache.md](docs/data-cache.md)). Each star's data is downloaded once. Star look-ups and the TOI/CTOI/TCE lists are shared between threads (for example, the TOI list takes 0.2 s from the cache instead of 37 s).
- **Shared verdicts table** ([docs/verdicts.md](docs/verdicts.md)). Every test on every star is written down once, so no search repeats work and old conclusions can be checked against new cutoffs.
- **Storage cap** ([docs/STORAGE.md](docs/STORAGE.md)). The project has 10 GB of shared storage. Bulk data (light curves, image cutouts) stays on each machine's own disk; only small look-ups are shared (cap 0.5 GB), and nothing over 5 MB goes in this repo. A cloud database is deferred until the site needs live data, outside contributors join, or results reach millions of rows.
- **Proposed shared toolkit.** Each run so far wrote its own search, pixel and fit scripts. The plan is one module per job in `tools/` (search, pixels, transit fit, null run, injections), all reading the same calibration files and tested the same way. The periodic gates are the first module moved (`tools/gates.py`).

## Known issues and limits

Each search's completeness (how much it could have found) is in the [limits table](docs/PROCESS_GUIDE.md#known-issues-and-limits) of the process guide. The main ones:

- Planet run 2 was blind above about 28 days on stars with short observing seasons (it found 12 of 24 known TOIs).
- The single-dip search finds only about 1 in 3 Saturn-sized single transits, and none below 0.2% depth.
- The circumbinary hunt needs a search that predicts transit times from the binary's orbit; without one it found the known planet TOI-1338 b just below the cutoff (23.7 vs 24.1).
- The white-dwarf search loses most of its injected planets at the rule that a signal must appear in two sectors.
- The gates reject more than a third of known planets (run 3: 43 of 69 pass).

## Notes

- No credentials are stored here. Scripts that query NASA ADS read a token from the environment; never commit one.
- Large raw files (TESS light curves and image cut-outs) are not committed. Each case's `data/README.md` says how to download them again.

## Licence

- **Code** (`tools/`, `tests/`, `site/` code, and every script in `cases/` and `searches/`): [MIT](LICENSE).
- **Text, figures and data** (reports, docs, case pages, plots, result tables): [CC BY 4.0](LICENSE-CC-BY-4.0.txt). Reuse freely with credit to Transit Trials.
- The archive data these results are built from (TESS, Gaia, ZTF, ASAS-SN and others) keep their own terms; see the [Data page](https://derek.io/transit-trials/sources/) and [`site/content/sources.yaml`](site/content/sources.yaml), and credit those archives too.
