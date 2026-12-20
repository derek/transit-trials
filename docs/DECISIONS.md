# Decisions and standing preferences

In plain words: this is the list of choices Derek has made about how Transit Trials works, with the
date of each, so that anyone (a person or an AI helper) can carry on the project from the repo alone.
The short rules are in [AGENTS.md](../AGENTS.md); this file gives the reason and the date. Newest
decisions are added at the end of each section. When Derek changes his mind, strike the old line
through (`~~...~~`) and add the new one with its date, so the history stays readable.

Moved here on 28 Nov 2026 from the project's working memory, so the project does not depend on it.

## Goal and tone

- **Goal: genuinely new discoveries from public data only** (from the start, 24 Nov 2026). Derek is not
  an astronomer: explain everything plainly. He likes findings stress-tested before they are believed.
- **Tone is science-focused, light on courtroom language** (27 Nov 2026). Say "vetting tests", "ruled out",
  "survives"; avoid accusatory words ("convicted", "guilty", "trial") in new text. Older records and
  folder names keep their wording.
- **Open every report and reply with the result in the first sentence**: it may be read aloud (27 Nov 2026).

## Tiers and names

- **Tier ladder** (27 Nov 2026): Strong candidate (vetted, and TRICERATOPS false-positive probability
  under 1.5%: the mean of 5 or more runs, else the worst run; NFPP shown, not judged) > Vetted > Weak
  candidate > Unconfirmed signal > Ruled out. Details: [PROCESS_GUIDE.md](PROCESS_GUIDE.md#tier-ladder-27-nov-2026).
  **Never say "validated"** and never call a candidate a planet or give it a "b" name.
- **When in doubt, downgrade** (3 Dec 2026): "Always be pessimistic until all the data is convincing." When a
  test's result depends on a reasonable choice (which data, which method, which copy of a catalogue), judge the
  tier by the less favourable credible result, not only the one the default rule gives. A case moves back up only
  when all the data is convincing. First applied to TTC-0007: Strong -> Vetted, because its TRICERATOPS
  score was about 1% on 2020-21 data but 10-21% on 2023 data ([TTS-0164](../searches/TTS-0164/README.md)).
- **Case numbers, no code names** (27-28 Nov 2026; code names dropped 20 Dec 2026): every case has `number: TTC-NNNN`. Cases and stars are referred to only by catalogue id (TIC, TOI, Gaia DR4 ...) and case number, never by a nickname; `code_name` was removed from every `case.yaml` and the build rejects it (Derek: "Don't refer to nickname anywhere. Drop the concept."). DIPLO release code names are a separate thing and stay. Searches are `TTS-NNNN`.

## Sharing outside the project

- **Zenodo is the project's archive** (28 Nov 2026). Flag Derek whenever a case or result looks worth a
  Zenodo record. **Derek uploads to Zenodo himself**; helpers only prepare the bundle. Never switch the
  repository on in Zenodo (that would make every release a permanent DOI). Bundles and their state:
  [RECOVERY.md](RECOVERY.md#zenodo-bundles).
- **ExoFOP is the goal for a Strong candidate** (Derek, 6 Dec 2026: "don't submit to ExoFOP is a bad rule";
  replaces "No ExoFOP submissions", 27 Nov 2026). Recommending an ExoFOP community TOI (CTOI) is fine, in
  helpers' write-ups and on pages. ExoFOP still takes a CTOI only once it is published in a refereed journal and
  needs approved upload access (checked 6 Dec 2026), so the route is [SHARING.md](SHARING.md). Each actual
  submission or contact stays Derek's call.
- **No new papers on a helper's own initiative** (27 Nov 2026). Draft one only when Derek asks for that
  paper. Existing drafts (including TIC 167304040's) stay untouched in the project folder `papers-private/`,
  out of the public repo.
- **No outreach to astronomers without Derek's go-ahead.** TIC 93622019's radial-velocity outreach is on hold
  (28 Nov 2026) until its Zenodo record exists; then Derek decides.
- **Nothing outside the project** (ExoFOP, VSX, journals, e-mail) without Derek's explicit go-ahead.

## How runs are done

- **Cheap triage gates first** (26 Nov 2026): catalogue cross-match, known TOIs/EBs, crowding, odd/even,
  secondary eclipse before pixel tests, injections or TRICERATOPS.
- **Log every new or changed process step** in [PROCESS_GUIDE.md](PROCESS_GUIDE.md), in the same pull request.
- **Ask when to run long runs** (28 Nov 2026, replaces the 26 Nov "cloud at night" rule): for anything
  expected to take over 10 minutes (full searches, the deep scorecard, long builds), the helper asks Derek
  once on a decision card: **Now**, **In 3 hours**, **Tonight** (first hour from 8 PM Pacific, random
  minute) or **Helper's choice** (recommended). Helper's choice means: now when Derek, a pull request or other
  work is waiting on the result; otherwise tonight. If Derek has not answered within 30 minutes, helper's
  choice applies, so nothing stalls. Runs nobody is watching (hourly searches, scheduled tasks) don't ask:
  they use helper's choice. The helper always says when the run will start and finish. Regular search
  runs keep their own schedule (every hour).
- **Regular searches, every hour** (26 Nov 2026 hourly; paused 27 Nov; back on 28 Nov 6:32 AM PT; slowed to
  every 3 hours 28 Nov 9:47 PM PT, because runs take 20-40 minutes and hourly mostly added overlap and noise in
  the queue; back to hourly at 47 past on 29 Nov 4:44 PM PT, Derek: "update the three hour check to instead be
  hourly"; on 3 Dec 2026 Derek asked for every 4 hours at 47 past, so runs start at 00:47, 04:47, 08:47, 12:47,
  16:47 and 20:47 UTC): a new search on a fresh target, never repeating an earlier one, up to 6 a day. A run is skipped if
  the previous one is still going (lock file under 100 minutes old), which matters while the machine is busy
  with hunts and scorecards. Rules: [ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md); the
  folder and file names keep the word "hourly".
- **Every hunt thread opens by describing its topic** (29 Nov 2026, Derek: "have the threads describe their topic at
  the beginning"): one short plain-language message on what is hunted, why it is interesting and how the search
  works, before the work starts ([ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md) section 1b).
- **The topic intro is kept with the search and shown on its page** (30 Nov 2026, Derek: "Ensure those are added
  to the search documents and the search's individual page on the website"): `intro: {what, why, how}` in the
  search's `site/content/runs.yaml` entry, shown under "About this search"; the site build requires it. Searches
  from before the rule got intros written from their write-ups.
- **Every hunt reports suggested test improvements, and the coordinator is judicious with them** (29 Nov 2026,
  Derek: "be judicious about the recommendations. You are the research coordinator and are tasked with ensuring
  the quality of science stays high"). Each hunt's final report ends with a short list of test weaknesses it
  measured, with counts, the cost of the obvious fix and how sure it is, or "none"; items also go in the ledger.
  Hunts never change tests. The coordinator starts a fix thread only for a weakness that recurs across
  independent runs or clearly costs real planets; ideas that rescue one signal, rest on a handful of stars or
  have no measured cost stay in the ledger. Every judging change still goes through the deep scorecard and the
  never-get-worse rule ([ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md) section 3b).
- **Extra Gaia focus until about 9 Dec 2026** (28 Nov 2026): hourly runs take Gaia DR4 preparation lines
  first (the "Gaia focus" section of the ledger).
- **Never get worse** (26 Nov 2026): validation scores may only stay the same or improve (scorecard, AGENTS.md).
- **Unmeasured is not a pass; hold-out tests refit from scratch; check odd/even on every eclipsing binary
  before timing it** (catalogue periods were doubled). Lessons from 26-28 Nov 2026.
- **A blind test of the vetting** (TTS-0057, 28 Nov 2026): its answer key is sealed in the project folder
  and must not enter the repo before every star is run; only the fingerprint
  ([searches/TTS-0057/prereg/HASHES.txt](../searches/TTS-0057/prereg/HASHES.txt)) is public.
- **Blind tests follow docs/BLIND_TESTS.md** (Derek asked for better DR4 blind tests, 3 Dec 2026): read only
  allow-listed tables with `tools/blindkit.py` (the 2 Dec single-star test had read ESA's candidate list and a
  Hipparcos spectral type), seal the prediction with a SHA-256 posted in chat before the go and registered in
  `docs/blind_tests/SEALS.csv`, name the DR4 column each prediction is checked against, score by the fixed rule,
  and log stated probabilities in `docs/blind_tests/CALIBRATION.csv`. Never open an answer key.
- **Stand-alone toolkit first, Kepler/K2 after** (28 Nov 2026): the toolkit becomes a download anyone can
  run (working name DIPLO, Dip Investigation Pipeline for Light-curve Observations; plan in the thread
  "Make the toolkit a stand-alone download"). Derek asked to hold off on the Kepler/K2 integration until
  DIPLO is finished; the 1 Dec scheduled task was cancelled, and Kepler will build on DIPLO's single copy
  of the data cache. Exomoons stay waiting on Kepler.
- **DIPLO replaces the in-repo toolkit only when the results are identical** (28 Nov 2026, Derek: "when
  we're super duper confident it is exactly the same results"). At step 5 the code moves to derek/diplo and
  Transit Trials installs DIPLO instead of keeping tools/transit, only once: the deep scorecard on DIPLO
  matches the in-repo toolkit star for star (not just the totals); every existing case re-run on both gets
  the same verdict; and the exact DIPLO version is pinned. Each later DIPLO upgrade is a testing-flow change
  (deep scorecard first, nothing worse). Frozen cutoff files ship inside DIPLO unchanged and stay under
  tools/frozen.py; the scorecard, verdicts table, cases, searches and site stay in Transit Trials.
- **DIPLO 0.x releases are for shaking out install and packaging bugs, not for real science** (28 Nov 2026,
  Derek). Release candidates (0.1.0rc1 onwards) go to PyPI to test the publishing path and installs on other
  computers. Transit Trials keeps developing and running its own toolkit meanwhile; the cut-over to DIPLO
  comes in a few days, under the identical-results rule above.
- **DIPLO 1.0 waits for professional review; the switch happens at a 0.x** (29 Nov 2026, Derek: "hold off on
  1.0 until it's actually reviewed and useful for science ... not something a paper can cite"). Transit Trials
  switches to DIPLO at a 0.x release once the identical-results rule above is met and DIPLO steps 4 (one copy of
  the download code) and 5 (newcomer guide) are done, before `diplo inject`, `survey`, `scorecard` and `timing`
  are built, so they are built once (Derek chose this on 29 Nov). The in-repo toolkit is not reviewed either, so
  nothing is lost; both stay described as unreviewed. 1.0 needs every check in DIPLO's docs/STANDALONE.md "Before
  1.0" list plus that review.
- **DIPLO version numbers** (29 Nov 2026, Derek: "Yes"): release candidates 0.1.0-rcN until DIPLO matches the
  toolkit; then 0.1.0, the first non-RC release and the one Transit Trials switches to (Derek merges it after
  testing); then 0.2, 0.3, ... as new commands land; 1.0 only after professional review. The "every case re-run
  on both" check runs on GitHub (Derek: not his Mac): the workflow `DIPLO case re-runs`
  (`.github/workflows/diplo-cases.yml`, started by hand with the exact DIPLO version) runs each periodic case in
  `tests/data/diplo_case_reruns.csv` through both on the same light curves and compares them test by test
  (`tools/diplo_compare.py`; a missing run is not measured, never the same). Since the switch (30 Nov 2026, PR #291) the same workflow is the
  **DIPLO upgrade check**: it runs the pinned DIPLO and a newer one (an exact PyPI version, or a derek/diplo branch
  such as `next-0.2`) on every case and shows, case by case, what a move of the pin would change. A release with no
  science change must show every case the same; a science change shows what moved.
- **DIPLO's slow checks run nightly, not on every release candidate** (30 Nov 2026, Derek: "Yes, make it nightly
  now"). Each release-candidate PR still installs fresh on Linux, Intel Mac and Apple-silicon Mac, runs the test
  suite and one real star; TIC 38699429 with all 20 TRICERATOPS runs and the ten known answers run every night on main
  (derek/diplo `nightly.yml`). A release candidate does not merge while the latest nightly run failed; an
  official version (0.1.0 and later) still runs everything on its own release PR before it merges (by Derek until
  2 Dec 2026, then by the release bot below 1.0: see "DIPLO releases itself" below).
- **Toolkit freeze until the switch to DIPLO** (30 Nov 2026, Derek: "We need to prioritize getting diplo
  integrated, so let's wind down any toolkit improvements"). Only the shape-test fix (with the shape-fit crash
  fix found on TTC-0014) and the single-dip fix finish. Nothing else changes `tools/transit`,
  `tools/gates.py`, `tools/vetting_gates.py`, `tools/lccache.py` or `calibration/` until DIPLO 0.1.0 is in
  ([SWITCH_TO_DIPLO.md](SWITCH_TO_DIPLO.md)); later improvements are built in derek/diplo first.
- **Transit Trials runs on DIPLO 0.1.0** (30 Nov 2026, Derek merged DIPLO 0.1.0 after his Mac test). DIPLO matched
  the in-repo toolkit on every check (deep scorecard 28 of 28 lines, 16 of 16 case re-runs, drift.py identical), so
  the switch pull request pins `diplo==0.1.0` and removes `tools/transit`, `tools/gates.py`, `tools/vetting_gates.py`
  and `tools/lccache.py`. From now on every change to how a signal is found, measured or judged is made in
  derek/diplo (with the deep scorecard run here against the new version, nothing worse) and reaches this project as a
  pin bump, its own testing-flow PR. The way back is reverting the switch merge ([SWITCH_TO_DIPLO.md](SWITCH_TO_DIPLO.md)).
- **DIPLO releases itself; the pin bump opens itself** (2 Dec 2026, Derek: "Can you make the diplo release process
  more automated? That's going to require updating the rules, which I'm fine with", then "Yes, all of it"). This
  replaces "Derek merges every DIPLO pull request and official version". The idea is Lighthouse CI with a budget:
  what stays inside the budget ships by itself, and what breaks it waits for Derek. The budget is the deep
  scorecard's never-get-worse rule. In derek/diplo, the release bot (`scripts/release_bot.py`, docs/RELEASING.md)
  merges a pull request when its checks pass. Changes to `tools/`, `calibration/` or `pyproject.toml` also need the
  deep scorecard (run in DIPLO's CI against this repository's scorecard) with nothing worse. Only one science change
  (new cutoff file or shipped config) may land per release. Release candidates become official after a nightly
  run that includes them passes. The official release pull request runs the deep scorecard once more, and that
  run is the version's record. Here, `diplo-pin-bump.yml` (`tools/diplo_pin_bump.py`) opens the pin bump from that
  record (no second 3-hour run) and CI merges it when green. Still Derek's: 1.0 and later, Zenodo, any trade-off
  where a number gets worse (it waits red, or the pin bump is labelled `hold`), and a missing MOTIVATED_BY row.
  The Mac test is now for 1.0 only. The outside-archive check retries and only warns. Off switch: the derek/diplo
  repository variable `RELEASE_BOT=off`, or `hold`/draft on one pull request.
- **Every DIPLO release gets its own thread** (5 Dec 2026, Derek: all releases, release candidates, official
  releases and patches get their own threads; replaces the 3 Dec rule "always at least two release threads open"). Each
  release candidate, each official release and each patch has one thread, named for it (for example "Diplo 0.7.1-rc1",
  "Diplo 0.7.1"). When a release ships, the coordinator opens the thread for the next one in the same turn. Each
  thread still follows the release rules: one science change per minor release, the deep scorecard with nothing worse,
  and a release that builds on an unreleased one waits for it.
  When its release is on PyPI, the release thread runs `python3 tools/diplo_pin_bump.py nudge` so the Transit Trials
  pin bump starts at once (6 Dec 2026: GitHub skipped most of the hourly pin-bump runs, so 0.9.0 waited 3 hours;
  every hourly hunt runs the same nudge). The thread is done when the bump has merged or is held for Derek.
- **Every DIPLO release has a code name** (6 Dec 2026, Derek: "Plateau style names"): one plain word that says
  what it changed (0.8.0 Plateau, 0.9.0 Haze), shown in the GitHub release title (`DIPLO 0.9.0 "Haze"`), the release
  notes, Strata and Astrobot's release post. Never a case code name, never reused. Release threads stay titled
  x.y.z ("Diplo 0.9.1"). Rules and the list: derek/diplo docs/RELEASE_NAMES.md.
- **Keep the search queue balanced** (29 Nov 2026, Derek: "ensure things are prioritized correctly, and we aren't
  overweighting something"; asked for it nightly). The ledger's Queue holds only runnable lines, with themes
  alternating; blocked lines sit under "Waiting", big jobs under "Thread work" (hourly runs skip both); themes
  that came back negative several times move down unless the method changed; duplicates are merged. A nightly
  scheduled review does this and logs each change in the ledger's "Ledger review log". The third-star sweep
  (eclipse timing on every TESS eclipsing pair with a multi-year baseline) was added 29 Nov at the top of
  Thread work.
- **A fresh-star scorecard against overfitting** (29 Nov 2026, Derek: "Do it", after asking whether the system can
  overfit). Once a month a new set of 220 stars nothing has used (40 settled planets, 40 settled false positives,
  100 upside-down stars, 40 realistic fakes) is drawn with rules and seed fixed first, scored on main, and compared
  with the fixed scorecard; a clear gap raises an overfitting warning to Derek. Fresh sets never enter the ratchet,
  no pull request is scored on them, and only totals are public while a set is active. The fixed baseline stays as it
  is. Rules: [FRESH_SCORECARD.md](FRESH_SCORECARD.md); first set FS-01 in
  [searches/TTS-0069](../searches/TTS-0069/README.md).

- **Cloud runs on Modal** (1 Dec 2026): DIPLO runs on Modal from this repository ([cloud/modal/](../cloud/modal/README.md));
  Modal is not part of DIPLO. The runner installs exactly `requirements.lock` and redeploys automatically when
  the pin, `rules/` or the runner change on main. Budget: Modal's $30 monthly credit plus at most $15 a month in charges (Derek, 1 Dec 2026; a Modal spend limit of $15 stops all work past that).
  A report cache on diplodic.us (Cloudflare Worker + R2) is planned in derek/diplo `docs/REPORT_CACHE.md`.
  **Where each step runs** (Derek agreed, 1 Dec 2026): the search and the cheap gates run in the thread's own
  environment; only survivors that need the slow tests (pixel test, TRICERATOPS) are sent to the Modal runner
  (`POST /jobs`, at most 8 at a time). A very large quick screen may also go to Modal if thread time limits
  get in the way. Same rules, same results either way: a run that fails or times out on Modal is *not measured*.

- **A trained model's second opinion** (Derek, 1 Dec 2026): NASA's ExoMiner++ is shown as the peer of
  TRICERATOPS in each case's test report, information only (`tools/ml_opinion.py`, `ml_opinion` in case.yaml).
  It lives in Transit Trials for now and moves into DIPLO later as an optional extra (it needs Docker). It can
  only score signals NASA's pipeline also flagged. We never tune a test to agree with it; it gets a vote only
  after the deep scorecard and a blind test of its own. Trial report: project files `ml-second-opinion/`.

- **NASA leftovers batches paused** (Derek, 3 Dec 2026, decision card in thread "Reprioritize the hunt queue after
  DR4 day"): the 4-a-day batches of stars NASA's full-frame search flagged but never listed (started 2 Dec) stop
  until a thread explains why batches 1-4 recovered only 2-12 of 40 planted planets. Their hourly slots take
  ordinary targets meanwhile (ops/hourly/RUNBOOK.md). Derek decides when they resume.
  **Resumed as a trial** (Derek, 8 Dec 2026, "Yes" to the science advisor's question): the 08 and 20 UTC slots take
  a batch again on the current DIPLO. The first batch plants its fakes first; if fewer than 10 of the 40 noise-sized
  fakes are found and pass every cheap vetting test, the run blocks the queue file again and tells Derek
  (`hunts/queue/Q-0093.md` holds the rule, written before the batch).
- **A new kind of search builds its method before its sample** (5 Dec 2026; Derek asked whether the runbook could
  create a method on the fly for exotic hunts such as star families of six or more, and said yes to the fix). The
  hourly runbook's section 1c lists the steps: reuse a prior search, write the lead rule first, known answer first,
  a control made for the signal, planted fakes, one small slice, lead wording. Such a method only measures; it
  never changes a DIPLO gate ([ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md)).
- **Curiosities track** (Derek, 6 Dec 2026: "Feels like we spend a lot of time looking at planet candidates lately?"; he
  chose one run in four on a decision card). Odd non-planet things a hunt rules out (unlisted eclipsing pairs, odd
  dimming, drifting periods, flares, pulsating neighbours) are kept in `site/content/curiosities.yaml` and shown on the
  site's Curiosities page; at most one hourly run in four takes the oldest open one and explains it (already known,
  explained, still odd or inconclusive). A curiosity never changes a planet verdict, gate or cutoff, and nothing goes to
  VSX or anyone outside without Derek. Rules: [ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md) sections 1 and 3d.

- **Hourly work split** (Derek, 6 Dec 2026, decision card in thread "Review and tighten the hunt runbook"): after the Gaia
  focus ended (B28 finished with TTS-0208), hourly runs pick work by the UTC hour: 2 in 4 re-run old discards on the
  current DIPLO (0.8 and later), 1 in 4 follow-ups (hunch tests, named leads, NASA leftovers once resumed), 1 in 4
  curiosities. Rules: [ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md) section 1.

## Website and README

- **Case pages open with real pictures** (27 Nov 2026): a sky photo and the TESS view of the star, then
  plain-language cards. All case data comes from `case.yaml`.
- **Visual changes are website-only pull requests** (27 Nov 2026): keep every changed file under `site/`
  (or `tests/test_site.py`) so CI runs only the website checks. **Show Derek a few samples before a new look
  is rolled out** to every case; he likes being given options when a look isn't working.
- **Artist's impressions** (27 Nov 2026): one drawing per case from its numbers, with a caption saying what
  is measured and what is imagined. Derek's dislikes: dashed outlines, an in-image "Artist's impression"
  badge, mixed drawing styles, elements overlapping an outline, a candidate almost touching its star.
- **Plain numbers on cards** (27 Nov 2026): "11.7 days", not "11.718161 ± ..."; no jargon like "dip depth".
  Citations and outbound links are key to credibility: a redesign must not drop any.
- **"What we expect to see"** (28 Nov 2026): dated forecasts live in each case's follow-up box (case.yaml
  `predictions`), not on a page of their own. Every range comes from fit error bars. No freeze rule.
- **Menu: Cases · Searches · Learn** (28 Nov 2026). New explainer content becomes a Learn topic. Check pages
  at phone width (360-390 px) for sideways scroll before showing Derek.
- **README stays short** (27 Nov 2026): picture, pitch, AI note, small diagram, links to the site, License
  (US spelling). No Contributing section; ideas go to GitHub Discussions.
- **Name and home** (28 Nov 2026): Transit Trials, repository `derek/transit-trials`, site
  https://derek.io/transit-trials/. Old links are redirected by stubs in Derek's user-site repo.

## Lessons Derek asked us to keep

- **"Be more careful"** (28 Nov 2026): a fix pushed to a pull request that had already merged never reached
  the live site (TIC 289623211's caption). Before saying a fix "is in PR N", check that PR N is still open and
  contains the commit; if it merged, open a new PR. Before asking for review of a page, read the **whole
  built page**, including text the build writes itself (artist's-impression captions, cards), and check it
  for contradictions (for example a size word against the measured radius).
- **GitHub Actions minutes are a budget** (27 Nov 2026): iterate on a draft PR and push once when done;
  a billing refusal is not a test failure (tell Derek once, don't re-push).
- **Look for another source when a server is down** (3 Dec 2026, Derek: "Add a rule to always look for
  other sources of data when timeouts occur or servers are unavailable"). Prompted by the Heidelberg copy of
  Gaia timing out for hours on 3 Dec 2026 while ESA's own Gaia archive was running smoothly. Before calling a
  result *unmeasured* because of an outage, try another copy of the same data (same data release) and record
  which one answered. DIPLO's Gaia look-ups fall back to ESA's archive by themselves (derek/diplo, 3 Dec 2026).

- **Claude-written summaries run on the Platform credit** (Derek, 4 Dec 2026). The nightly ledger review and the
  write-ups of each search (topic intro, README, closing message) are written by Haiku through the Claude API,
  so they stop using Derek's plan tokens. Searches and vetting still run in the scheduled sessions. How it works,
  the key, and the checks on the model's output: [PLATFORM_CREDIT.md](PLATFORM_CREDIT.md).

- **Unvetted leads may be public** (Derek, 5 Dec 2026: "Relax the no public post before vetting rule. That doesn't apply anymore."). Ends the earlier rule of no public post (Astrobot or site) about Gaia DR4 black-hole hits or other leads before vetting. A lead may be named, with star IDs, but only as a lead or unvetted signal; the wording rules still hold (never discovered, confirmed or validated; no "planet"). Outreach to astronomers and Zenodo stay Derek's call. Astrobot's "What's next" page ([ops/astrobot/RULES.md](../ops/astrobot/RULES.md)) uses this.

- **One file per lead instead of the ledger** (Derek, 6 Dec 2026: "Yes", to the coordinator's plan after the DIPLO
  roadmap became Now / Next plus idea files). Queue jobs, hunch leads and suggested test improvements are files in
  `hunts/`, with history and pull requests; a run claims one through a small PR; the Done list is generated from the
  search READMEs; findings count the searches that saw them. The ledger is frozen with a pointer; its text is in
  `hunts/archive/`.

- **DIPLO is a tool anyone can clone** (Derek, 6 Dec 2026: "Diplo is a tool, with the idea that it can be cloned by
  anyone"). Anything about how this project runs its work (schedulers, the hourly steward, hunt queues, coordination,
  thread rules) lives here in Transit Trials, never in derek/diplo. DIPLO keeps the toolkit, its tests, its release
  tooling and its roadmap. First applied to the DIPLO steward ([STEWARD.md](STEWARD.md), `tools/steward.py`), moved
  out of DIPLO before it merged.

- **Workflow-file pull requests merge themselves too** (Derek, 7 Dec 2026: "How can I make those automatically go
  through?"; he added the repository secret `AUTOMERGE_TOKEN` to both repositories the same night). GitHub's built-in
  token may never change files in `.github/workflows/`, so until then every such pull request waited for Derek to
  merge it by hand. Now CI here (`ci.yml`, job auto-merge) and the DIPLO release bot merge those with the secret, and
  everything else with the built-in token, as before. All the other rules are unchanged: draft or `hold` stops a merge,
  the DIPLO merge freeze and deep scorecard still apply. If the token expires or is removed, these pull requests fail
  to merge (as before) and a person merges them; renew it in each repository's Settings > Secrets and variables >
  Actions.

- **Sealed blind sets are graded up to ten times, with per-star results sealed** (Derek, 7 Dec 2026, decision card
  in thread "Find more blind test stars"). After set D no never-used confirmed planet was left, so one grade per set
  had become the limit on DIPLO science. Rules: [BLIND_TESTS.md](BLIND_TESTS.md#reusable-grading-from-7-dec-2026).
  He chose two more fixes at the same time: free the stars that were only named by a list match or a different
  kind of study, after an audit, for a set E reported apart; and a fresh fake-planet bench on every release.

## Lessons from the Cadence release night

- **Lessons from the 7 Dec 2026 release night** (Derek approved on 8 Dec 2026, "Those sound good"):
  1. **Try a new or changed CI feature on a branch first.** A change to derek/diplo's `.github/workflows/` or release
     scripts gets one real run (hand-start the workflow on the branch) before a release depends on it. Trackway reuse
     (diplo PR 203) shipped untried and crashed on release PR 199, because `out/fp.json` was copied as a result
     (fixed in diplo PR 212).
  2. **Run the deep scorecard on a science pull request's draft early**, while it waits for its queue slot, so a
     never-get-worse failure is found before the slot and not at ship time. Cadence's first design failed at ship
     and needed a redesign and a second run. The existing rule stays: no pushes and no merges of main into a
     science pull request while its scorecard is in flight.
  3. **Every Now and Next science idea has a `code_name:`** (diplo docs/RELEASE_NAMES.md), so upcoming releases show a
     name on Strata and Astrobot's /next page. Whoever moves an idea to Next names it (STEWARD PROMOTE); diplo's
     after-ship step only moves up a Next item that has one and tells a person when none does.
  4. **The after-ship roadmap pull request moves the next item up itself** and adds a placeholder
     RELEASE_IMPACT entry if the release left none (it broke twice, Spotlight and Cadence, with an empty Now list).

- **Threads may mark ready without Derek** (Derek, 8 Dec 2026: "Threads may mark ready without me"). A thread that
  built a pull request marks it ready itself when its own checks and tests are done; it need not wait for him.
  Unchanged limits: no hand merges while a release check is in flight; no pushes or main merges to a science pull
  request while its deep scorecard is running; drafts opened to ask Derek (a worse number, a first public claim) and
  `hold` pull requests stay as they are until he says.

## Hunts run on the newest DIPLO

- **Hunts use the newest official DIPLO from PyPI; the pin is for CI only** (8 Dec 2026, Derek: "Can hunts just use the
  latest version of DIPLO instead of pinned?"). Why: the pin lagged (0.13.0 pinned while 0.15.0 was out, because GitHub
  skipped the hourly pin-bump schedule for 12 hours) and hunts ran on old science. How: `tools/hunt_diplo.py install`
  after the lock install; the exact version and release commit go into `provenance.json` (`diplo_release`), the search README
  and `code_version`, so results stay reproducible. The pin stays for CI, tests and the scorecard, where the same code must
  give the same answer; removing it would make every PR's result depend on the day it ran. Fallback: PyPI or install
  failure keeps the pin and records `source: pin`. The pin-bump bot also got a second hourly schedule (:11).

## Portability

- **The project must survive losing its working system** (28 Nov 2026). Rules, decisions, the schedule,
  the hourly runbook and nightly backups of the ledger, the Gaia DR4 plan and the verdicts table are kept in
  this repo: this file, [SCHEDULE.md](SCHEDULE.md), [RECOVERY.md](RECOVERY.md) and [ops/](../ops/).
