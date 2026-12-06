# Hourly search runbook

Revised 6 Dec 2026 (thread "Review and tighten the hunt runbook", Derek chose the 2/1/1 split): fixed hour slots replace
the Gaia focus, the lock has a heartbeat, the install and test steps are one command each, and runs read only the parts
of the ledger they need.

## Standing rules (Derek): read these first
1. **When in doubt, downgrade.** Every tier decision goes to the lower tier if the evidence is unclear.
2. **Wording:** say *candidate*, *signal*, *lead*, *archival analysis* or *vetting tests*. Never "discovered",
   "confirmed" or "validated" (AGENTS.md). Never call anything a planet or give it a "b" name.
3. **Unvetted leads may be public, worded as leads** (Derek, 5 Dec 2026; this replaced the 4 Dec "black-hole hits stay
   private" rule). That includes Gaia DR4 black-hole hits: star ids allowed, always called a lead or unvetted signal.
   Outreach, Zenodo and anything sent outside the project stay Derek's call.
4. **Never name the project lead** in anything public (site, README, runs.yaml, live feed, PR text): write "the project lead".
5. **No TRICERATOPS in an hourly run** (6 Dec 2026). It takes about 70 minutes a star and needs about 14 GB of memory,
   so it never fits the 55-minute box (TTS-0207 was killed for memory). Record it as **unmeasured** in the verdicts table
   and the README, and add the star to the "TRICERATOPS queue" line under "Thread work" in the ledger (create the line if
   it is missing). An unfinished or skipped TRICERATOPS run is never a pass.
6. **If an archive times out or is down, use another copy of the same data** before calling a result unmeasured:
   ESA vs Heidelberg for Gaia, MAST vs another archive, VizieR mirrors, the bulk files, or the shared cache
   (`/mnt/project-files/shared-data/`). Use only a copy of the same data release, and say which source answered in the
   README and the ledger "Done" line. Only when every source fails is it unmeasured (AGENTS.md, 3 Dec 2026).
7. **Times in Pacific** in anything Derek reads (messages, README prose). Ledger lines and the lock keep UTC.
8. **No new Claude Platform spend.** Only the three short write-ups of section 0c use it.

## Schedule and where things live
A scheduled task ("Star Search", docs/SCHEDULE.md) starts a fresh session every hour at 37 past and points it here.
**This file (`ops/hourly/RUNBOOK.md`, main branch) is the one true copy**; change runs by changing it in a pull request
(a results PR), not the task text. Where the task text and this file differ, this file wins: the task text is older.

Working files stay in the project folder `/mnt/project-files/hourly-searches/`: the ledger `LEDGER.md` (several runs and
threads write it, last write wins), its archive `LEDGER_DONE_ARCHIVE.md` (old "Done" lines, moved there nightly by
`tools/ledger_archive.py`), and the lock file `RUNNING`. The nightly backup copies both ledger files to `ops/hourly/`;
never edit those repo copies.

## 0. Only one run at a time
The lock file `RUNNING` holds one line: `start=<UTC> session=<your session id> beat=<UTC>`.
- **Live lock: stop quietly** (no message, no PR) if `beat` is under 30 minutes old and `start` under 100 minutes old.
  A lock with no `beat=` (old format) is live while `start` is under 100 minutes old.
- **Stale lock: take it over** otherwise, and note "stale lock taken over from <session>" in your ledger "Done" line.
- To take the lock, write the line, re-read it about 10 s later (network folder; last write wins), and go on only if it
  still holds your session id.
- **Heartbeat.** Right after taking the lock, start a background loop that refreshes `beat=` every 10 minutes:
  `(while sleep 600; do grep -q "session=$SID" "$LOCK" && sed -i "s/beat=[^ ]*/beat=$(date -u +%FT%H:%MZ)/" "$LOCK" || exit; done) &`
  (run it with the Bash tool's background option). If the session is paused, the beat stops and the next run takes over.
- **Check you still own the lock before every shared write**: the ledger "Done" edit, verdict rows, the push and the PR.
  If `RUNNING` no longer holds your session id, another run took over while you were paused (the 11:42 UTC run of
  6 Dec came back after 2 hours and duplicated TTS-0207). Then stop: mark any verdict rows you wrote with
  `vd.supersede()`, push nothing, open no PR, and add one ledger "Done" line saying so.
- Delete `RUNNING` when you finish, also when you stop early or fail (only if it still holds your id).

## 0b. Install the toolkit (about 1 minute)
If `/opt/dv/bin/python -c "import transit; print(transit.__version__)"` already prints the pinned version (the
environment's setup script may have installed it), skip to the `export` line. Otherwise, in the repository checkout,
use this command first; the plain system `pip install` fails in the cloud containers
(Debian's setuptools cannot build fbpca, memoization and oktopus), so do not try it:
```bash
uv venv -q -p 3.13 /opt/dv && VIRTUAL_ENV=/opt/dv uv pip install -q --require-hashes -r requirements.lock \
  && /opt/dv/bin/diplo-setup && VIRTUAL_ENV=/opt/dv uv pip install -q -r site/requirements.txt pytest
export PATH=/opt/dv/bin:$PATH LCCACHE_INDEX_GZIP=1
python3 -c "import transit; print(transit.__version__)"; grep '^diplo==' requirements.lock
```
The two versions must match; if they do not, or `import transit` fails, stop and say so in the ledger (never run on
another version). If `uv` is missing: `python3 -m venv /opt/dv && /opt/dv/bin/pip install -U pip setuptools` and then the
same `pip install --require-hashes -r requirements.lock`. The shared cache stays `/mnt/project-files/shared-data/`.
`LCCACHE_INDEX_GZIP=1` keeps the merged shared index gzipped, so it fits under the 0.5 GB shared cap (2 Dec 2026).

Then run `python3 tools/diplo_pin_bump.py nudge` (a few seconds). If a newer official DIPLO is on PyPI and no bump is
open or running, it starts the pin-bump workflow, which GitHub's hourly schedule often skips (6 Dec 2026: 3 runs in
23 hours). This run still uses the version pinned now; the next run picks up the new pin once CI merges the bump.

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
docs/PLATFORM_CREDIT.md. Put the length limit in the input file too (intro: 80 words, section 1b).

## 1. Pick the target by the hour (Derek, 6 Dec 2026: 2 / 1 / 1)
**Read only what you need from the ledger.** It is long and every run pays to read it. Run
`grep -n '^## \|^### ' LEDGER.md` to find the sections, then read only: the section your slot uses (below), the
"Hunch leads" heading lines, and the last 6 entries under "Done". To check a search is not a repeat, `grep` for its
stars, sample or method in `LEDGER.md`, `LEDGER_DONE_ARCHIVE.md`, `searches/README.md` and `site/content/runs.yaml`
(same method on the same kind of star in the same region or sample = a repeat); do not read those files whole.

The slot is the run's start hour (UTC) modulo 4:

| Slot | Hours (UTC) | Takes, in this order |
|---|---|---|
| 0: follow-ups | 00, 04, 08, 12, 16, 20 | NASA leftovers batch (08 and 20 only, once resumed); else a hunch lead or a follow-up line (below) |
| 1: curiosities | 01, 05, 09, 13, 17, 21 | the oldest open `small` curiosity (section 3d); else as slot 2 |
| 2 and 3: re-runs | the other 12 | the first unclaimed line under "Re-runs on the new DIPLO"; else the first unclaimed Queue line |

If the slot's own list is empty, or every line in it is blocked (data down after trying other copies, `large`, needs the
active fresh scorecard set), fall through: slot 1 to slot 2, slot 0 and slot 2 to the first unclaimed Queue line. If the
Queue is empty too, invent a genuinely different search and add it as a Queue line first. **Claim before you work:** add
your "Done" line starting `CLAIMED <UTC>` (or `HUNCH TEST H-NNNN CLAIMED`, `CURIOSITY C-NNNN CLAIMED`, `RERUN CLAIMED`),
and mark the source line CLAIMED, in one edit. Lines under "Thread work" and "Waiting" are never for hourly runs.

**Slot 0, follow-ups.** NASA leftovers are paused (3 Dec 2026, until DIPLO 0.9 at the earliest); while paused, the 08 and
20 UTC runs are ordinary slot-0 runs. Otherwise look at the newest slot-0 line under "Done": if it was a `HUNCH TEST`, take
the first Queue line that is a follow-up of a named star or lead (it says "Follow-up on" or "deep follow-up"), skipping
one marked "after H-NNNN" while that hunch is still open; if not, take the oldest open `small` hunch lead
(`python3 tools/hunch_leads.py list`) and run its TEST exactly as written (section 3c). A hunch test or follow-up never
changes a gate or cutoff; it only measures. A follow-up that needs TRICERATOPS does everything else and queues
TRICERATOPS (rule 5).

**Slots 2 and 3, re-runs of old discards (DIPLO 0.8 and later).** Past hunts ruled signals out with gates that have since
changed (0.8.0 widened the flatness test G1_oot's size bar, for example). The ledger section "Re-runs on the new DIPLO"
lists one past search per line, oldest discards first. If the section is missing or empty, the run builds it instead
(that counts as the run): from the verdicts table, find signals that failed only a test that changed since their run's
`code_version` (DIPLO's CHANGELOG says which), group them by search, write one line per search with the star count, and
re-run the first slice in the time left. A re-run:
- uses the same stars and, where they still work, the same scripts (light curves through `tools/hunt_kit.py`), on the
  pinned DIPLO, with the upside-down run and planted fakes like any hunt;
- reports, star by star, the old verdict next to the new one, and the cutoff from the new upside-down run;
- marks old rows with `vd.supersede()` only when the old gate was replaced because it was too strict (AGENTS.md); else
  the old rows stay as the record of the old method;
- calls a signal that now passes a lead to be vetted (cheap gates, pixel, LEO-Vetter, literature), never a new find.

**NASA leftovers (when resumed).** `python3 tools/nasa_leftovers.py claim --session <id>` then
`python3 tools/nasa_leftovers.py screen START END`; search the chosen stars with DIPLO from scratch; plant both the usual
1-4 Earth-radius fakes and 40 sized to each star's noise (`tools/snr_fakes.py`) and report both found fractions with
their 95% ranges. Write "NASA's automatic search logged it, but it was never listed as a candidate", never "new
detection". Details: docs/PROCESS_GUIDE.md step 3 and docs/nasa_leftovers_fakes/README.md.

The Gaia focus (28 Nov to 9 Dec) ended early: its last list, B28, finished on 6 Dec with TTS-0208. Gaia section lines
still open are treated like Queue lines. An idea too big for about 40 minutes: do one slice and put the rest back in the
Queue as new lines that name the scripts to reuse.

## 1b. Describe the topic first, briefly (Derek, 29 Nov 2026)
Right after claiming, post one plain-language message in the run's thread: **at most 80 words, three sentences**: what
the hunt looks for, why it is interesting, how the search checks itself (cheap tests, upside-down copy, planted fakes).
No jargon without a short explanation; Derek is not an astronomer. Draft it with `writeup --kind intro` (section 0c).
This is the one message every run sends; section 4 decides whether to write again. Put the same text in the search's
`site/content/runs.yaml` entry as `intro: {what, why, how}`, edited for the page ("we", not "I"); the site build needs it.

## 1c. A new kind of search: build the method before the sample (Derek, 5 Dec 2026)
Some Queue lines ask for something no earlier hunt has measured (families of six or more stars, a fourth body in
leftover eclipse timing, planets in unstable-looking spots, tilted orbits). There is no DIPLO gate for these, so the
run builds a small method on the spot. That is allowed, because the method only measures: it never changes a DIPLO
gate or cutoff (section 2). Before the first star of the real sample, in this order:
1. **Find a prior search.** Check `searches/README.md` and the ledger "Done" list for the same method on the same kind
   of star. If one exists, reuse its scripts: from `tools/` if they were moved there, else copy them into your search folder and say from where.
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
- **An hourly run does not change search or vetting checks** (gates, cutoffs, toolkit vetting code). Such a change is a
  testing-flow PR with the deep scorecard (AGENTS.md), which does not fit in an hour. Log any weakness under "Findings
  for the regression-gate baseline scorecard" in `LEDGER.md` instead, and list it in the final report (section 3b).
- Follow the repo's `AGENTS.md` and `docs/PROCESS_GUIDE.md`. The toolkit is the installed DIPLO (`import transit`,
  `gates`, `lccache`, `vetting_gates`; the `diplo` command), plus the shared helpers in `tools/`.
- **Skip stars already on a published list** before searching (Derek, 6 Dec 2026: any list, every Gaia DR4 candidate list
  included). Run `python3 tools/prefilter.py sample.csv --out searches/TTS-NNNN/data` (needs a `tic` column; ~1.5 min
  for 30 stars) and search the stars in `to_hunt.csv`, "unlisted" ones first, then "unlisted, partly unmeasured" ones.
  Keep `already_listed.csv` and `prefilter_sources.json` in the search folder, and say in the README which lists were
  not measured. Search a listed star only on purpose, labelled as a check of a known object. In the B28 list, 10 of the
  36 stars that dipped were already on T16 or another list; the pre-filter flags all 10 (PR #528).
- **Light curves: `tools/hunt_kit.py`** (6 Dec 2026). `hunt_kit.py sources sample.csv` says which stars have a TESS-SPOC
  or QLP light curve; `hunt_kit.py tesscut data/sources.json` makes our own full-frame light curves for the rest, with the
  aperture on the target's own pixel; `hk.load(tic, tesscut_dir)` gives the search the same curve, and
  `with hk.loader_for_pipeline(tesscut_dir):` lets DIPLO's `triage_star` and `deep_periodic` vet that same curve. Do not
  copy loader or TESScut scripts from older search folders: the TTS-0205..0208 copies put the aperture on the brightest
  middle pixel, which can be a neighbour (TIC 332506555 read ~1,100 ppm there, ~15,000 ppm on its own pixel).
  Keep the TESScut folder in place until the deep tests end (their worker processes reload the curve).
- **Own-photometry depth check.** For a signal found in our own TESScut curve, compare its depth with the catalogue's
  (Gaia's, a TOI's) or with a 1-pixel aperture on the target. A ratio outside about 0.5-2 means a neighbour's light is
  mixed in: the signal is unmeasured until the pixel test settles where it is.
- Before testing any star, check the verdicts table (`import verdicts as vd`, `/mnt/project-files/shared-data/verdicts/`)
  and skip stars already settled for that test. Get all data through `lccache` (shared cache first).
- Order: cheapest gates first (catalogue cross-match, known TOIs/EBs, crowding, odd-even, secondary eclipse); pixel tests,
  injections and LEO-Vetter only for what survives; TRICERATOPS never here (rule 5). Set cutoffs from an upside-down
  (null) run on the same sample. Gates: the newest `periodic_gates_vN` and `deep_tests_vN` shipped with the pinned DIPLO
  (on 0.8.0: `periodic_gates_v10`, `deep_tests_v9`). Skip any signal row with a non-empty `dup_of` (it reuses a stronger
  signal's dips). A giant-sized dip that fails only the size gate G3 is a lead, never a pass.
- **Planted fakes decide what a negative means.** Report the found fraction of planted fakes per brightness bin (about
  0.5 mag wide) with its 95% range. Stars in a bin where fewer than 1 in 4 fakes came back are **too faint to tell**:
  list them as unmeasured for this search in the README and runs.yaml funnel, and do not count them in a clean negative
  (TTS-0203..0208 found only 3-4 of 12-13 fakes at G 13.4-14.9).
- **Gaia edge-on eclipse slices (line B24):** after copying the latest slice's scripts, copy
  `tools/gaia_edgeon/scripts/{cat40,classify,s05}.py` over the three of the same name (README there).
- **New kind of search:** section 1c. When a set of per-run scripts has been used twice, move it into `tools/` (as
  `tools/hunt_kit.py` and `tools/gaia_edgeon/` were) in a results PR, so later runs share one copy.
- Time box: aim to finish in 40 minutes, hard stop at 55. If you run out of time, record a partial run and queue the rest.
- Append one verdicts row per star and test (`vd.Run(...)`), including `unmeasured` ones.

## 3. Record
- Commit to a new branch (`git checkout -B <branch>`; check `git status -sb`): the search folder `searches/TTS-NNNN/`
  (plain-language README, provenance.json; number from `python3 site/tools/new_case_ids.py --next-search`, checked again
  just before committing because numbers race), a `runs.yaml` entry with the same `number:` whose funnel starts with
  "Stars searched", and `cases/TTC-NNNN/` (`--next-case`) with `case.yaml` for anything that survives. A new archive used
  by `tools/` gets an entry in `site/content/sources.yaml`. Don't touch `ops/` (the nightly backup owns it), except this
  runbook when you are deliberately changing it.
- **Local checks (about 2 minutes):** `git fetch -q --tags origin`, then `pytest -q tests/test_site.py`,
  `python3 tools/frozen.py`, `python3 tools/hunch_leads.py check` and `python3 tools/curiosities.py check`. Do not run
  the full `pytest tests` locally (it stalls for over 30 minutes on the slow simulated tests): CI runs the results-PR
  tests on the PR. If the run changed anything under `tools/` or `tests/`, also run those test files.
- If you added or changed a process step, add it to `docs/PROCESS_GUIDE.md` in the same PR.
- Before writing that NASA never detected a signal, also check NASA's full-frame (TESS-SPOC FFI) detection report at
  MAST (`known.ffi_check`); the bulk TCE lists cover 2-minute targets only (AGENTS.md).
- Check you still hold the lock (section 0), then open the PR with `gh api repos/derek/transit-trials/pulls ...` (not
  `gh pr create`). CI merges it when tests pass. Open it as a **draft** if it makes a first public claim of a new
  candidate or sets a `publication` date: those wait for Derek.
- Append a one-line result to "Done" in `LEDGER.md`: target, stars searched, outcome, PR, data source used, minutes.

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
  reads off the active fresh scorecard set (AGENTS.md). Gaia DR4 black-hole hits may be leads too, worded as in rule 3.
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
- A candidate that survives every gate, a curiosity that stays "still odd", or anything that needs Derek's decision:
  one short plain-language message (he is not an astronomer), with the PR link and times in Pacific.
- Never submit anything outside the project (ExoFOP, VSX, journals, email) without his go-ahead.
- If the same failure (outage, CI red) hits 3 runs in a row, tell Derek once and say what it's waiting on.
- GitHub Actions minutes are a budget. If CI refuses to start with a billing or spending-limit message, don't push again
  to retry: leave the PR open, note it in the ledger line, and tell Derek once.
