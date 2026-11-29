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
- **Case numbers and code names** (27-28 Nov 2026): every case has `number: TTC-NNNN` and a one-word
  `code_name` in its `case.yaml` (Ember, Carousel, Goliath, ...). Use the code name when talking with
  Derek, always next to the catalogue id, never instead of it. Searches are `TTS-NNNN`.

## Sharing outside the project

- **Zenodo is the project's archive** (28 Nov 2026). Flag Derek whenever a case or result looks worth a
  Zenodo record. **Derek uploads to Zenodo himself**; helpers only prepare the bundle. Never switch the
  repository on in Zenodo (that would make every release a permanent DOI). Bundles and their state:
  [RECOVERY.md](RECOVERY.md#zenodo-bundles).
- **No ExoFOP submissions** (27 Nov 2026): ExoFOP needs a professional affiliation. The route for a Strong
  candidate is [SHARING.md](SHARING.md), and only with Derek's go-ahead.
- **No new papers on a helper's own initiative** (27 Nov 2026). Draft one only when Derek asks for that
  paper. Existing drafts (including Trinity's) stay untouched in the project folder `papers-private/`,
  out of the public repo.
- **No outreach to astronomers without Derek's go-ahead.** Goliath's radial-velocity outreach is on hold
  (28 Nov 2026) until its Zenodo record exists; then Derek decides.
- **Nothing outside the project** (ExoFOP, VSX, journals, e-mail) without Derek's explicit go-ahead.

## How runs are done

- **Cheap triage gates first** (26 Nov 2026): catalogue cross-match, known TOIs/EBs, crowding, odd/even,
  secondary eclipse before pixel tests, injections or TRICERATOPS.
- **Log every new or changed process step** in [PROCESS_GUIDE.md](PROCESS_GUIDE.md), in the same pull request.
- **Long runs go in the cloud at night** (26 Nov 2026, Derek's choice on a decision card): anything
  expected to take over 10 minutes (full searches, the deep scorecard, long builds) is scheduled for the
  first hour from 8 PM Pacific, at a random minute, and the helper says when it will run. Derek can always
  ask for a run now. Search runs every 3 hours are the exception (he asked for regular runs). Ask again after 26 Dec 2026.
- **Regular searches, every 3 hours** (26 Nov 2026 hourly; paused 27 Nov; back on 28 Nov 6:32 AM PT; slowed to
  every 3 hours 28 Nov 9:47 PM PT, because runs take 20-40 minutes and hourly mostly added overlap and noise in
  the queue): a new search on a fresh target, never repeating an earlier one, about 8 a day. A run is skipped if
  the previous one is still going (lock file). Rules: [ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md); the
  folder and file names keep the word "hourly".
- **Extra Gaia focus until about 9 Dec 2026** (28 Nov 2026): hourly runs take Gaia DR4 preparation lines
  first (the "Gaia focus" section of the ledger).
- **Never get worse** (26 Nov 2026): validation scores may only stay the same or improve (scorecard, AGENTS.md).
- **Unmeasured is not a pass; hold-out tests refit from scratch; check odd/even on every eclipsing binary
  before timing it** (catalogue periods were doubled). Lessons from 26-28 Nov 2026.
- **A blind test of the vetting** (TTS-0057, 28 Nov 2026): its answer key is sealed in the project folder
  and must not enter the repo before every star is run; only the fingerprint
  ([searches/TTS-0057/prereg/HASHES.txt](../searches/TTS-0057/prereg/HASHES.txt)) is public.
- **Stand-alone toolkit first, Kepler/K2 after** (28 Nov 2026): the toolkit becomes a download anyone can
  run (working name DIPLO, Dip Investigation Pipeline for Light-curve Observations; plan in the thread
  "Make the toolkit a stand-alone download"). Derek asked to hold off on the Kepler/K2 integration until
  DIPLO is finished; the 1 Dec scheduled task was cancelled, and Kepler will build on DIPLO's single copy
  of the data cache. Exomoons stay waiting on Kepler.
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
  the live site (Whisper's caption). Before saying a fix "is in PR N", check that PR N is still open and
  contains the commit; if it merged, open a new PR. Before asking for review of a page, read the **whole
  built page**, including text the build writes itself (artist's-impression captions, cards), and check it
  for contradictions (for example a size word against the measured radius).
- **GitHub Actions minutes are a budget** (27 Nov 2026): iterate on a draft PR and push once when done;
  a billing refusal is not a test failure (tell Derek once, don't re-push).

## Portability

- **The project must survive losing its working system** (28 Nov 2026). Rules, decisions, the schedule,
  the hourly runbook and nightly backups of the ledger, the Gaia DR4 plan and the verdicts table are kept in
  this repo: this file, [SCHEDULE.md](SCHEDULE.md), [RECOVERY.md](RECOVERY.md) and [ops/](../ops/).
