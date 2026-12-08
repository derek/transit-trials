# Proposal: from planet hunting to "anything interesting about a star" (7 Dec 2026)

*Status: proposal, nothing built. Asked for by Derek, 7 Dec 2026 ("I feel like we focus too much on looking for
planets. More generally, I want this project to be able to look at any star system, and find interesting things").*

## The idea in plain words

Today every hunt asks one question: "is there a planet here?" Everything else the data shows (a hidden second star,
flares, a pulsating star, an odd brightness change) is dropped, or saved only as a curiosity when a hunt trips over
it. The proposal: give any star a **star report**. A battery of small detectors each asks one question of the public
data, and the report ranks what is left by **surprise**: how odd it is, and how little anyone has already published
about it. A planet becomes one of many things the report can say, not the only one.

## What "interesting" means, ranked by what the data can honestly show

Ranked by (how well public data can show it) x (how rarely it is already listed) x (how cheaply we can test it).

| Rank | Kind of find | What shows it | Honest test | Already exists |
|---|---|---|---|---|
| 1 | Hidden companion star (binary, triple) | Gaia DR4 orbit solutions and epoch astrometry, Gaia RUWE, Hipparcos-Gaia proper-motion anomaly, radial-velocity scatter, eclipse timing | Orbit fit vs a no-companion fit; same period in a second data set; neighbour check (a nearby star can fake a wobble, as in TTS-0232) | `pma`, `gaia_checks`, `lamost`, ETV hunts, DR4 orbit fits, prefilter flag `known_binary` |
| 2 | Eclipsing pairs no list has | TESS light curve (fold at 2x the Lomb-Scargle period; odd/even depths), Gaia DR3/DR4 EB lists, TESS EB catalogue, VSX | Harmonic fit with bootstrap; pixel check that the eclipse is on the target | Curiosities kit (TTS-0210, 0212, 0217), prefilter |
| 3 | Variable stars: pulsators, spotted rotators, unlisted variables | TESS (and Gaia epoch photometry, ZTF, ATLAS, ASAS-SN) | Period + amplitude + shape class vs VSX and ZTF type; stability across sectors | Mirror test and spin gates inside DIPLO (used to reject, not to report) |
| 4 | Flares and activity | TESS 2-minute and 20-second data | Flare finder run on the upside-down curve too (same treatment, chance level from it) | None |
| 5 | Odd behaviour vs the catalogue | Star's measured brightness, colour, size (Gaia + 2MASS) vs what the catalogue says it is | Disagreement larger than the catalogue's own scatter, on stars with clean data | `star.py` (size), `star_dust` |
| 6 | Changes over time: period drift, dimming episodes, brightness dips seen by both TESS and Gaia | Per-sector fits; Gaia epoch photometry | Same signal in two independent instruments (as in TTS-0229) | Single-dip gates |
| 7 | Planets | As today | As today, with DIPLO's tiers | Everything |

Things I would **not** promise from public data: surface features, chemistry, or anything needing spectra. We can
point at what deserves a spectrum, not measure it.

## How the report would work

```
star in  ->  gather (cached, with mirrors)  ->  detectors  ->  novelty check  ->  ranked report
```

1. **Gather.** One star, one fetch: TESS light curve or pixels, Gaia DR3/DR4 rows, neighbours within a few
   arcseconds, catalogue rows. This is `data.star` and `lccache` today. The server-down rule applies: a failed source
   gets its mirror; if every copy fails, that detector says **not measured**, never "nothing found".
2. **Detectors.** Each detector is a small function with the same shape: input = the gathered star, output =
   `{found, strength, chance level, not measured, plain sentence, evidence files}`. The chance level always comes from
   running the same detector on a control (the upside-down light curve, or matched stars), as DIPLO already does for
   planets. A detector that cannot say what chance looks like is not allowed into the ranking.
3. **Novelty check.** The existing pre-filter (`tools/prefilter.py`) answers "is this already on a list?" for TOI/T16,
   every Gaia DR4 candidate list, VizieR and SIMBAD. The report reuses it per finding, not per star: a star can be a
   known eclipsing pair and still have an unlisted third body. Wording is "unlisted (on no list we checked)",
   never "new" or "discovered".
4. **Rank by surprise.** Score = how far above chance x how few lists mention it x how many independent data sets
   agree. When in doubt, downgrade (the project's standing rule). Output tiers in plain words: *Worth a look*,
   *Leave for later*, *Explained / already known*, *Not measured*. The planet tier ladder stays for planets only.
5. **Lead with pictures and a plain sentence** (Derek's 6 Dec output-style rule), technical numbers lower down.

## Where the code lives

* **Detectors and the report format: DIPLO** (derek/diplo). They are general tools anyone can run on any star, so they
  belong in the package, as new modules beside `gaia_checks`, `pma` and `standard_report` (report.json already gathers
  results in a versioned format; a `star-report` section extends it). A new detector ships the usual way: one idea file
  in `docs/ideas/`, a frozen cutoff file, a release, the deep scorecard where it touches planet results. Report-only
  detectors that change no planet verdict cannot make the scorecard worse, but still need their own blind test (below).
* **What to look at, when, and how it is queued: Transit Trials.** Which stars the hourly hunts feed to the report,
  the share of runs it gets, claims, curiosity follow-ups: all in `hunts/`, `tools/hunt_queue.py` and the runbook.
  Nothing about scheduling goes into DIPLO.
* **Curiosities stay the front door for oddities** (`site/content/curiosities.yaml`, kinds already include eclipsing
  pair, pulsating star, spotted star, flare, odd dimming, period change, neighbour star). A report finding that scores
  as *Worth a look* creates a curiosity entry instead of a new list, so the follow-up machinery (about 1 hourly run in
  4, TTS-0210/0212/0217) is reused as is.

## How we would test it honestly (before trusting any detector)

Every detector gets the same four steps, written down before it is run:

1. **Known answers.** Run it on stars whose answer professionals have already settled: confirmed eclipsing binaries
   and TFOPWG-listed binaries, known pulsators, Gaia-solved orbits, stars with published flare rates. It must find
   them at a stated rate (Wilson 95% range quoted, any fraction from fewer than ~200 trials).
2. **Injections.** Add fake signals (a fake third-body wobble, fake flares, fake eclipses at known depths) to real
   light curves; report what fraction comes back, by size. This gives the "what could we have missed?" table.
3. **Upside-down / shuffled controls.** Same detector on flipped or shuffled data, and on quiet stars; the false-alarm
   rate sets the cutoff, as with planets.
4. **Sealed blind set.** A set of stars whose answers are hidden from whoever builds the detector, graded once
   (the existing blind-set machinery: `tools/blindkit.py`, fresh sets A to E). The pool of unused confirmed planets
   is empty (see `blind-star-supply`), but binaries, variables and flare stars are plentiful, so the first
   non-planet blind set can be drawn from them. No tuning to a single star.

An outage, timeout, empty input or missing value is **not measured**, never "nothing interesting".

## Risks

* **The surprise score rewards junk.** Instrument glitches and neighbours' light look interesting. Mitigation: the
  pixel check and neighbour check are part of the report from the start, not extras.
* **Scope creep.** Seven kinds of find is too many to ship together. Build one at a time, ranked as above.
* **Cost.** Reports must stay cheap by default (no TRICERATOPS), as in DIPLO's "fast by default" rule.
* **Wording.** "Interesting" is not a claim. Nothing is called discovered, confirmed or validated, and nothing is
  submitted to VSX, ExoFOP or anywhere else without Derek.

## Three first steps (pick one, or all in order)

1. **Retell the hunt as a report, on stars we already know (smallest, about a day).** Write the report format and
   run two detectors that already exist (Gaia companion flags + proper-motion anomaly, and the eclipsing-pair
   harmonic fit from the curiosities kit) on 50 stars whose answers are known. Output a one-page report per star.
   Nothing new in DIPLO yet; this shows what the report looks like and how often it is right.
2. **Add the first new detector: variable-star classifier (about 2-3 days).** Ranks 3 and 2 together: period,
   amplitude, harmonics, odd/even, class (eclipsing, pulsating, spotted, unlisted), checked against VSX and ZTF. It
   re-uses what DIPLO already measures, has the most known answers to blind-test against, and feeds the curiosities
   track directly.
3. **Change what the hourly hunts look at (no code, about an hour).** Let the existing curiosities slot run "report
   on a random unlisted star" instead of only following up oddities, so we start collecting the rate of surprises
   per star before building more.

My recommendation: **1, then 2.** Step 1 settles the report's shape cheaply; step 2 is the first genuinely new
capability. Step 3 can start any time.
