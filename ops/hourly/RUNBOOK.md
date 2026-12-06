# Hourly search runbook

## Standing rules (Derek, 4 Dec 2026): read these first
1. **When in doubt, downgrade.** Every tier decision goes to the lower tier if the evidence is unclear.
2. **Wording:** say *candidate*, *signal*, *archival analysis* or *vetting tests*. Never "discovered", "confirmed" or
   "validated" (AGENTS.md). Never call anything a planet or give it a "b" name.
3. **Gaia black-hole hits stay out of public text until vetted.** No topic intro, README, runs.yaml text, live-feed
   post or ledger-quote naming a Gaia black-hole hit before the vetting tests are finished; Zenodo comes first and
   outreach is Derek's call.
4. **Never name the project lead** in anything public (site, README, runs.yaml, live feed, PR text): write "the project lead".
5. **TRICERATOPS runs locally** (the Modal route was never set up; do not use it). It takes about 70 minutes per star.
   If it would not finish inside the time box (section 2), record that star's TRICERATOPS result as **unmeasured** in
   the verdicts table and the README, and queue a follow-up line in the ledger. An unfinished or skipped TRICERATOPS
   run is never a pass and never counts as "no false-positive risk".
6. **If an archive times out or is down, use another copy of the same data** before calling a result unmeasured:
   ESA vs Heidelberg for Gaia, MAST vs another archive, the bulk files, or the shared cache
   (`/mnt/project-files/shared-data/`). Use only a copy of the same data release, and say which source answered in the
   README and the ledger "Done" line. Only when every source fails is it unmeasured (AGENTS.md, 3 Dec 2026).

## Schedule
Derek asked (2026-11-26) for a new search on a fresh target each time. The cadence has changed several times
(3 hours on 29 Nov, hourly on 30 Nov, every 4 hours on 3 Dec) and **since 4 Dec 2026 it is hourly again, at 37 past**
(every hour at :37 UTC; the first one is 15:37 UTC, 7:37 AM Pacific). A scheduled task (docs/SCHEDULE.md) starts a
fresh session each time and points it at this file. Because the cadence is shorter than a long hunt, **the step 0
lock matters**: a run that finds a live lock stops quietly and the next one comes an hour later. The folder and file
names say "hourly"; "hourly run" below means one of these runs.

**This file (`ops/hourly/RUNBOOK.md` in derek/transit-trials, main branch) is the one true copy
since 28 Nov 2026.** `/mnt/project-files/hourly-searches/RUNBOOK.md` is only a pointer here. To
change how hourly runs behave, change this file in a pull request (a results PR: CI runs the quick
tests), not the scheduled task and not the pointer.

**Working files stay in the project folder:** the ledger `/mnt/project-files/hourly-searches/LEDGER.md`
(several runs and threads claim lines in it, so it must be one shared, instantly-updated file) and
the lock file `RUNNING` there. A nightly backup copies the ledger to `ops/hourly/LEDGER.md` in the
repo; **never edit that repo copy**, it is overwritten each night. If the project folder is ever
lost, restore the ledger from that copy (docs/RECOVERY.md).

## 0. Only one run at a time (skip if the previous run is still going)
- Look at `/mnt/project-files/hourly-searches/RUNNING`. If it exists and its start time is
  less than 100 minutes old, another run is still working: **stop now, quietly** (no message,
  no PR). This keeps runs from piling up and costing double. A run is never queued for later: the
  next one comes at its normal time.
- A lock older than 100 minutes is left over from a run that crashed (runs stop by 55 minutes):
  take it over, and note "stale lock taken over" in your ledger "Done" line.
- Otherwise write `RUNNING` with the current UTC time and your session id, re-read it ~10 s
  later (network folder; last write wins), and continue only if it still holds your id.
- Delete `RUNNING` when you finish, also when you stop early or fail.

## 0b. Install the toolkit (DIPLO, pinned)
Since 30 Nov 2026 the toolkit is the DIPLO version pinned in `requirements.lock`, not a folder in `tools/`.
Before searching, in the repository checkout: `pip install --require-hashes -r requirements.lock && diplo-setup`.
`python3 -c "import transit; print(transit.__version__)"` must print the pinned version (0.1.0); if it does not,
or `import transit` fails, stop and say so in the ledger (never run on another version). The shared cache stays
`/mnt/project-files/shared-data/`, set by the same `LCCACHE_*` variables as before.
Before any run, also `export LCCACHE_INDEX_GZIP=1` (from DIPLO 0.4.0, Derek's choice of 2 Dec 2026): the merged
shared index is written gzipped, about 15x smaller, so it fits under the 0.5 GB shared cap. Every reader on
0.4.0 takes both formats, so nothing is lost if a merge writes plain CSV instead.

## 0c. Write-ups go through the Platform credit (Derek, 4 Dec 2026)
The searching and judging stay in this session. The three pieces of prose a run writes (topic intro, search README,
closing message) are drafted by Haiku on the Claude Platform credit, which does not use Derek's plan tokens:
`pip install anthropic`, put every fact and number the text may use in one or more files (counts, the file each came
from, the cutoffs, the upside-down result), then
`python3 tools/platform_llm.py writeup --kind intro|readme|closing --input FILE... --out DRAFT.md`.
The tool still writes the draft, but it exits 3 and lists any number that is not in the input files or any banned word
(discovered, confirmed, validated): fix the input or the text, never ship past that warning. Read the draft against the
raw output before using it; a headline number still comes from the raw file, not from the draft (AGENTS.md). If the
API is down or the key is missing, write the text yourself and say so in the ledger "Done" line. Setup and limits:
docs/PLATFORM_CREDIT.md.

## 1. Pick a fresh target
- **NASA leftovers batches are PAUSED (Derek, 3 Dec 2026).** Four batches in a row (TTS-0137, 0145, 0149, 0154) found
  only 2-12 of 40 planted planets, so a clean negative there says little. Until a thread finds out why (ledger
  "Thread work") and Derek resumes them, runs in the 02, 08, 14 and 20 UTC hours pick a target like any other run
  (below). Do not claim a batch. The steps below are kept for when they resume. When they resume, they run at most
  2 a day, in the 08 and 20 UTC runs, not every hour. Why recovery was low, and what changed in
  the screen, is in docs/nasa_leftovers_fakes/README.md (3 Dec 2026). When they resume, plant two sets of fakes:
  the usual 1-4 Earth radii, and 40 sized to each star's noise with `tools/snr_fakes.py` (in the work folder:
  `python3 <repo>/tools/snr_fakes.py sample.csv K N PER SEED` writes run/snr_fakes_K.jsonl, then `--summary run/snr_fakes_*.jsonl`). Report both
  found fractions with their 95% ranges; the second one says how weak a clean negative is.
- *(Paused)* **NASA leftovers batch (Derek, 2 Dec 2026).** Once resumed, runs that start in the 08 or 20 UTC hour
  (midnight and noon Pacific) take a NASA leftovers batch instead of anything below, Gaia focus included. These are stars
  NASA's full-frame search (TESS-SPOC) flagged that never became a TOI or CTOI; Ember was one. Steps:
  `python3 tools/nasa_leftovers.py claim --session <your session id>` prints the batch's pool rows, then
  `python3 tools/nasa_leftovers.py screen START END` reads NASA's report for each star and writes
  `/mnt/project-files/hourly-searches/nasa-leftovers/batch_START_END.json` with its planet-like stars (about 12 of
  400). Search those stars with DIPLO from scratch, upside-down run included, like any other hunt; NASA's numbers
  only chose them. Every survivor's NASA lists check will say NASA logged the dip: that is expected, so write
  "NASA's automatic search logged it, but it was never listed as a candidate", never "new detection". Record the
  pool rows in the ledger "Done" line and the search README. If `pool.csv` is missing, rebuild it with
  `python3 tools/nasa_leftovers.py build` (about 5 minutes) before claiming.
- Read `/mnt/project-files/hourly-searches/LEDGER.md`, project memory, `searches/README.md` and `site/content/runs.yaml`
  in derek/transit-trials. Never repeat a search already listed there (same method on the
  same kind of star in the same region/sample).
- **Hunch leads (Derek, 5 Dec 2026), at most one run in four.** `LEDGER.md` has a section "Hunch leads": one line per
  hunch that an earlier hunt wrote in its README (section 3c). First look at the last three hunt lines under "Done"
  (skip review and thread lines). If none of them starts with `HUNCH TEST`, take the oldest open lead marked `small`
  (`python3 tools/hunch_leads.py list`) instead of the Gaia focus or Queue line, and claim it by putting `CLAIMED <UTC time>`
  at the start of its line (as for any ledger line) before you start. Otherwise skip hunch leads this run, so they never crowd out the queue.
  Skip a lead whose data are down (try another copy of the data first, section 0 rule 6), whose test needs the
  active fresh scorecard set, or that is marked `large` (a thread takes those). The lead's own TEST and HELD UP IF
  lines are the plan: run the test as written, do not change what counts as "held up" after seeing the numbers.
  A hunch test never changes a gate or cutoff (section 2); it only measures.
- **Curiosities (Derek, 6 Dec 2026), at most one run in four.** Odd things that are not planets (section 3d) are listed in
  `site/content/curiosities.yaml`. If this run did not take a hunch lead and none of the last three hunt lines under
  "Done" starts with `CURIOSITY`, take the oldest open `small` curiosity that is not marked CLAIMED
  (`python3 tools/curiosities.py list`) instead of the Gaia focus or Queue line, and claim it by starting your "Done" line
  with `CURIOSITY C-NNNN CLAIMED <UTC time>` before you start. With the hunch rule this gives roughly hunch, curiosity,
  queue, queue. Skip a curiosity whose data are down (try another copy first, section 0 rule 6) or that is `large`.
  How to follow one up: section 3d.
- Until 2026-12-09: first take the first unclaimed [hourly] line under "Gaia focus" in `LEDGER.md`
  (section A only before 2026-12-02 12:00 UTC, section B only after). Otherwise:
- Lines under "Thread work" and "Waiting" in `LEDGER.md` are not for hourly runs (big jobs for a
  dedicated thread; ideas blocked on data or a fix). A nightly review keeps the Queue balanced.
- Take the first idea under "Queue" in `LEDGER.md` that is not claimed. If the queue is
  empty, invent a new one that is genuinely different and add it.
- An idea too big for ~40 minutes: do one slice (one sky region, one magnitude range,
  first N stars by brightness) and put the rest back in the queue as new lines.
- Move the line to "Done" with `CLAIMED <UTC time>` before you start the work.

## 1b. Describe the topic first (Derek, 29 Nov 2026)
- Right after claiming the line, post one short plain-language message in the run's thread describing the
  topic (draft it with `writeup --kind intro`, section 0c): what kind of object or signal the hunt looks for, why it is interesting, and how the search works
  (what the cheap tests and the upside-down check do). Derek is not an astronomer; no jargon without a
  one-line explanation. This intro is the one message every run sends, even a run that ends as a clean
  negative; after it, section 4 below decides whether to write again.
- **Save the intro with the search (Derek, 30 Nov 2026).** Put the same intro in the search's entry in
  `site/content/runs.yaml` as `intro: {what, why, how}` (what it looks for / why it matters / how it works),
  edited for the page: "we" rather than "I", no "I'll write again" line. The search's web page shows it under
  "About this search", and the site build stops on a search without one (site/README.md, "Adding a search").

## 1c. A new kind of search: build the method before the sample (Derek, 5 Dec 2026)
Some Queue lines ask for something no earlier hunt has measured (families of six or more stars, a fourth body in
leftover eclipse timing, planets in unstable-looking spots, tilted orbits). There is no DIPLO gate for these, so the
run builds a small method on the spot. That is allowed, because the method only measures: it never changes a DIPLO
gate or cutoff (section 2). Before the first star of the real sample, in this order:
1. **Find a prior search.** Check `searches/README.md` and the ledger "Done" list for the same method on the same kind
   of star. If one exists, reuse its scripts (copy them into your search folder and say from where).
2. **Write the lead rule first.** In the README, before any sample result, write what counts as a lead, with the number
   (for example "shared sky motion within 1 km/s and a chance rate under 1%"). Like a hunch's HELD UP IF line, it is
   not changed after seeing the numbers. If you must change it, keep the first rule and report both.
3. **Known answer first.** Run the method on at least one object where the answer is already known (a published
   system, a case of ours, a known planet) and one where it should find nothing. If it misses the known answer, stop:
   the run is a method run, recorded as *unmeasured* for the sample, and the problem goes in section 3b.
4. **A control made for the signal.** The upside-down light curve fits transits only. Pick the control that breaks the
   signal you are looking for while keeping everything else: shuffled sky positions or distances for star groups,
   shuffled or time-reversed timings for timing wobbles, decoy periods, random catalogue hosts for planet catalogue
   tests. Run the real sample and the control through identical steps (AGENTS.md), and set any cutoff from the control.
5. **Planted fakes.** Plant a few made-up signals of the kind sought, at sizes near the cutoff, and say how many come
   back. A method that recovers none cannot report a "none found".
6. **One small slice.** The first run is the method plus its known answer, control and fakes, on a small slice. Put the
   rest of the sample back in the Queue as new lines that name the scripts to reuse.
7. **Words.** Anything this kind of method turns up is a lead (or an unconfirmed signal), never a planet, a new star
   system or "confirmed". Say in the intro (section 1b) that the method is new and what it was checked on.

When the same method has run twice, move its scripts from the search folder into `tools/<name>/` with a README (in a
results PR, no science change), so later runs share one copy. A method that should judge candidates in DIPLO goes to
section 3b as a suggestion; it becomes a gate only through a DIPLO science release.

## 2. Work cheaply (Derek's standing rule: triage gates first)
- **An hourly run does not change search or vetting checks** (gates, cutoffs, toolkit vetting code). The
  "never get worse" scorecard is merged (PR #31), so such a change is now a testing-flow PR with the deep
  scorecard (AGENTS.md), which does not fit in an hour. Log any weakness you find under "Findings for the
  regression-gate baseline scorecard" in `LEDGER.md` instead, and list it in the final report (section 3b).
- Clone derek/transit-trials (shallow) and follow its `AGENTS.md` and `docs/PROCESS_GUIDE.md`.
  Use the installed DIPLO toolkit from step 0b (`import transit`, the `diplo` command) and the remaining shared
  helpers in `tools/`. The scheduled task's own text still says "the shared toolkit in tools/": since 30 Nov 2026
  that means the DIPLO pin (`tools/transit`, `gates.py`, `vetting_gates.py` and `lccache.py` now come from the
  installed package).
- Before testing any star, check the verdicts table (`import verdicts as vd`,
  `/mnt/project-files/shared-data/verdicts/`); skip stars already settled for that test.
  Get all data through the cache (`/mnt/project-files/shared-data/`, `import lccache`).
- Order: cheapest gates first (catalogue cross-match, known TOIs/EBs, crowding, odd-even,
  secondary eclipse), expensive steps (pixel tests, injections, TRICERATOPS) only for what
  survives. Set cutoffs from an upside-down (null) run on the same sample.
- **Gaia edge-on eclipse slices (line B24, fixed 5 Dec 2026):** after copying the latest slice's scripts, copy
  `tools/gaia_edgeon/scripts/{cat40,classify,s05}.py` over the three of the same name (README there). They read the TESS Ten Thousand
  vetted list (Kostov+2025 table3) and the SuperWASP list by TIC/position, name the VizieR mirror used, and keep
  an upside-down copy that is clearly weaker than the real signal from failing the triage rule. Still run `tools/literature.py` on every lead.
- Time box: aim to finish in 40 minutes, hard stop at 55. If you run out of time, record
  what was done as a partial run and queue the remainder.
- Append one verdicts row per star and test (`vd.Run(...)`), including `unmeasured` ones.

## 3. Record
- Commit to a new branch in derek/transit-trials: the search folder
  `searches/TTS-NNNN/` (plain-language README, provenance.json; the next number from
  `python3 site/tools/new_case_ids.py --next-search`), a `runs.yaml` entry with the same `number:`,
  and `cases/TTC-NNNN/` (`--next-case`) with `case.yaml` for anything that survives (layout since PR #125, 28 Nov 2026). Run `pytest tests` and
  `python3 tools/frozen.py` first. Don't touch `ops/` in your PR (the nightly backup owns it), except
  this runbook when you are deliberately changing it.
- If you added or changed a process step, add it to `docs/PROCESS_GUIDE.md` in the same PR
  (Derek's standing rule: log every new or changed step).
- Start the run's `runs.yaml` funnel with "Stars searched" (it feeds the homepage's stars-per-day figure), and
  if the run used an archive new to `tools/`, add it to `site/content/sources.yaml` (the build fails otherwise).
- Before writing that NASA never detected a signal, also check NASA's full-frame (TESS-SPOC FFI) detection
  report for the star at MAST; the toolkit reads only the TCE lists (see AGENTS.md).
- Open the PR with `gh api repos/derek/transit-trials/pulls ...` (not `gh pr create`). CI
  merges it automatically when tests pass. Open it as a **draft** instead if it makes a
  first public claim of a new candidate or sets a `publication` date: those wait for Derek.
- Append a one-line result to "Done" in `LEDGER.md`: target, stars searched, outcome, PR.

## 3b. Suggested test improvements (Derek, 29 Nov 2026)
Every hunt's final report (the search README and the closing thread message) ends with a short
**Suggested test improvements** list, or the word **none**. "None" is a normal answer: most runs should give it.
- **Only list what this run measured.** Each item says: the weakness (which gate or step, in plain words); the
  evidence, as counts from this run's own output with the file it came from (fake planets planted and lost,
  known planets or TOIs wrongly ruled out, upside-down signals that got through, with a 95% range when the
  count is from fewer than about 200 trials); and how sure you are (**clear**: the loss is well outside the
  range and has an identified cause; **likely**; or **hunch**: a pattern on a handful of stars).
- **Say both sides.** If loosening a gate would keep more real signals, say how many upside-down signals or
  known false positives the same change would also let through on this run. A suggestion with no number for
  the cost is a hunch.
- **Not a suggestion:** a change that would only rescue this run's own signal (that is the `motivated_by`
  trap, AGENTS.md); an outage, timeout or missing data (those are *unmeasured*, not a test weakness); a
  weakness the ledger's findings list already has (add your numbers to that line instead of a new one); and
  anything read off the active fresh scorecard set ([docs/FRESH_SCORECARD.md](../../docs/FRESH_SCORECARD.md)).
- Copy each item to "Findings for the regression-gate baseline scorecard" in `LEDGER.md` as before.
- **A hunt never changes a test itself** (section 2). The coordinator reads these lists and starts a fix thread
  only for a weakness that shows up in two or more independent runs, or one whose cost to real planets is
  clear on its own (known planets or several planted fakes lost, outside the 95% range). Everything else stays in
  the ledger. A fix is a testing-flow PR: new calibration file, deep scorecard, nothing worse, and the
  `motivated_by` row when a particular star prompted it.

## 3c. What we think: a short "Hunch" section (Derek, 4 Dec 2026)
Every hunt's `searches/TTS-NNNN/README.md` has a short **Hunch** section (2-4 sentences, plain words) just above
"Suggested test improvements". It says what the run suggests beyond its measured result: what was expected versus
what was seen (with the counts), what you suspect and why, and what would test it. Example: "If every Gaia orbit
were a real Jupiter-sized companion, about 68 transiting ones should have shown up. Only 2 did, so many short
speed-only orbits on bright stars probably are not companions."
- Say it is a **hunch, not a finding**, and keep the numbers tied to the run's own output (name the file).
- If the run has no hunch, write "Hunch: none this run". Do not invent one.

### Hunch leads in the ledger, and recording whether a hunch held up (Derek, 5 Dec 2026)
Until now only the Astrobot feed read hunches; no hunt did. Now each real hunch becomes a lead the hourly runs can test.
- **When you write a real hunch, add its ledger line** under "Hunch leads > Open hunches" in
  `/mnt/project-files/hourly-searches/LEDGER.md`, in the same edit as your "Done" line. Format, one line:
  `- H-<your TTS number> [open, small|large] (TTS-NNNN, short name) HUNCH: <one sentence, with the counts> TEST: <a test that can run on public data, with the script or data to start from> HELD UP IF: <the result that would count, with the number or range, written now, before anyone tests it>. (added <date> by TTS-NNNN)`
  `small` = fits one hourly run (about 40 minutes, data already in the cache); `large` = needs a thread or a long run.
  If the test is already a Queue line, say so in the lead and mark it `large` so nobody runs it twice. "Hunch: none this run" adds no line.
- **Do not add a lead for something a hunt cannot test** (a hunch about wording or Derek's choices), or one that
  reads off the active fresh scorecard set (AGENTS.md). Black-hole hits from Gaia DR4 stay out, as in rule 3.
- **When a run tests a lead**, put `HUNCH TEST H-NNNN` at the start of its "Done" line, run the TEST exactly as written,
  and add a `## Hunch follow-up` section to its README (above "Suggested test improvements") that names the lead
  (`H-NNNN`, the TTS that had the hunch), says the verdict and gives the numbers with the file they came from and a 95%
  range for any fraction from fewer than about 200 trials. Verdict words: **held up** (the HELD UP IF result happened),
  **did not hold up**, or **inconclusive** (the test was unmeasured, or the numbers are within the range of chance).
  **When in doubt, it is not "held up".** An outage or a missing value is `inconclusive`, never "held up".
  Then move the lead's line to "Settled hunches":
  `- H-NNNN [held up|did not hold up|inconclusive] tested in TTS-MMMM (date): <numbers>. Astrobot: pending`.
  "Held up" does not make the hunch a finding: it stays a lead until a result passes the vetting tests or a paper.
- **A follow-up can raise a new hunch.** If the test suggests one, it gets its own README hunch and ledger line as above.
- Before opening the PR, run `python3 tools/hunch_leads.py check` (exit 0 = every README hunch has a ledger line and
  every settled line has a follow-up section). Exit 2 means the ledger could not be read: say so, do not skip it quietly.
- **Astrobot (ops/astrobot/RULES.md) posts the outcome.** Its "Hunch follow-up" rule reads your `## Hunch follow-up`
  section. Keep it plain and free of anything private, as for the Hunch section.
- The scheduled task text needs no change: it sends every run to this file.
- The Astrobot feed (astrobot.derek.io) reads the newest `searches/TTS-*/README.md` files to write its public
  "here is what I suspect and why" posts. So write for a general reader, and keep out anything that must not be
  public: an unvetted lead presented as a find. Since 5 Dec 2026 (Derek) unvetted leads and Gaia DR4 black-hole hits
  may be public, worded as leads or unvetted signals (star IDs allowed), never discovered, confirmed or validated.

## 3d. Curiosities: odd things that are not planets (Derek, 6 Dec 2026)
The hunts look for planets, but they also see eclipsing pairs no list has, dimming with an odd shape, periods that drift,
flares on stars that should be quiet, a neighbour that pulses. These used to be noted in a README and dropped. Now they
are kept in `site/content/curiosities.yaml` (shown on the site's Curiosities page), and runs follow them up (section 1).

**Logging one (any hunt).** When your run rules out a signal that is still odd, add an entry in the same PR:
- Only if something is unexplained or unlisted: a star that VSX or an eclipsing-pair list already has at the same period is
  not a curiosity. At most two per run; pick the oddest.
- `python3 tools/curiosities.py next` gives the id. Fill every field (the file header explains them): what was seen with
  the numbers, the one question a follow-up should answer, the file that shows it, which catalogues were checked and which
  copy answered (or "Not checked"), and `size` (small = fits one run with data in the cache).
- The planet verdict does not change. A curiosity is never a candidate and never a reason to change a gate or cutoff.
- If the question is already an open hunch lead, say so in `question` (as C-0006 does for H-0193).

**Following one up (the claimed run).** Its own search folder `searches/TTS-NNNN/` and runs.yaml entry, as for any hunt.
Cheapest first:
1. **Is it already known?** VSX, SIMBAD, the Gaia DR3 variability tables (`vari_classifier_result`,
   `vari_eclipsing_binary`), the TESS eclipsing-binary lists (Prsa 2022, TESS Ten Thousand), ASAS-SN and ZTF variable
   lists, and `tools/literature.py`, within about 2 arcminutes. Use another copy when one is down (VizieR Harvard,
   HEASARC) and say which answered. A match at the same period (or 2x, 1/2) is **already known**: name the catalogue.
2. **Is it on this star?** TESS pixels are 21 arcseconds wide: check the contamination ratio and the brightest neighbours,
   and where it matters the pixel test.
3. **What is it?** Fold it, compare odd and even cycles, look at the shape (sharp eclipse, smooth wave, one-sided blip),
   the frequency spectrum, and whether the period or depth changes from sector to sector.
4. **Settle it**, and set `status` and `followed_up {date, search, outcome}` in the yaml:
   - **already known**: on a list at the same period (name it);
   - **explained**: an ordinary explanation fits, with the numbers (spotted star, ordinary pulsator, contact pair, a
     neighbour's light);
   - **still odd**: every ordinary explanation you tried failed, each with its number. Use this sparingly (when in doubt,
     it is explained or inconclusive). Tell Derek in one short message (section 4) and add a Queue or hunch line for the
     next step. Nothing goes to VSX or anyone outside the project without his go-ahead;
   - **inconclusive**: the data could not answer (an outage, too few points). Never call a missing measurement explained.
5. Write a `## Curiosity follow-up` section in the README (above "Suggested test improvements") naming the id, the
   verdict, the numbers with the files they came from, and what was checked. Words: "unlisted" (on no list we checked),
   never "new", "discovered" or "confirmed". `python3 tools/curiosities.py check` must pass before the PR (the site build
   runs it too).
6. A follow-up can raise a new curiosity or a hunch; log it the same way.

## 4. Tell Derek only when it matters
- Clean negative or partial run: no message beyond the topic intro (section 1b); the ledger and PR are the record.
- A candidate that survives every gate, or anything that needs Derek's decision: one short
  plain-language message (he is not an astronomer), with the PR link.
- Never submit anything outside the project (ExoFOP, VSX, journals, email) without his go-ahead.
- If the same failure (outage, CI red) hits 3 runs in a row, tell Derek once and say what
  it's waiting on.
- GitHub Actions minutes are a budget (it ran out on 2026-11-27; Derek raised it). If CI refuses to start
  with a billing or spending-limit message, don't push again to retry: leave the PR open, note it in the
  ledger line, and tell Derek once.

## Gates in use (updated 2026-11-27)
Use the toolkit's current periodic gates (`periodic_gates_v6`, with the starspot-echo gate G1_echo, PR #73)
and skip any signal row with a non-empty `dup_of` field (from pipeline.triage_star) as a candidate: it reuses
a stronger signal's dips. A giant-sized dip that fails only the size gate G3 is a lead, never a pass.
