# The steward: starting the next science item by itself

Releasing DIPLO is automatic (the release bot merges, scores and releases: derek/diplo
[docs/RELEASING.md](https://github.com/derek/diplo/blob/main/docs/RELEASING.md)). Until
7 Dec 2026 nothing *started* the next science item, noticed a stuck pull request or turned a recurring hunt finding
into an idea file unless someone happened to look. The steward does that once an hour (Derek, 6 Dec 2026). It lives in Transit Trials, not in DIPLO: it is about how
this project runs its work, and DIPLO stays a tool (Derek, 6 Dec 2026). It only reads DIPLO's ROADMAP.md and
docs/ideas/ files, and opens docs pull requests there.

It is two parts:

- **`tools/steward.py`**, a plain script that reads DIPLO's roadmap and idea files, both repositories' open pull
  requests and this project's hunt findings, and prints what needs doing. It never merges, closes, edits or starts
  anything. Most hours it prints `STEWARD: quiet` and the run ends at once, so a quiet hour costs very little.
- **An hourly scheduled task** in the Transit Trials project (name "DIPLO steward", listed in
  [SCHEDULE.md](SCHEDULE.md)) that runs the script and follows the steps below. The task's own prompt only says
  "follow docs/STEWARD.md on main", so the steps are changed here, by pull request.

## What the script reports

| Section | When | What the run does |
| --- | --- | --- |
| START | fewer than 3 science items still being built (Derek's token cut, 6 Dec 2026). An item whose pull request is marked ready is built and only waiting its turn to ship: it uses no slot (Derek, 7 Dec 2026) | asks the coordinator to open a science thread for the top Next item not in flight, with the message the script prints |
| NUDGE | a ready pull request green but unmerged for over 3 h; a failed check; a release pull request open over 6 h (not one that lists only documentation, chore, test or CI changes: DIPLO's release bot holds that one on purpose and starts no checks, so it is not nudged; 8 Dec 2026, diplo 0.17.1); a release pull request whose required check (`release checks`, `trackway` or `deep scorecard`, which are commit statuses, not check runs) has been red for over 30 min (1 h until 9 Dec 2026; derek/diplo's release bot opens a `release-blocked` issue at the same moment, and an open one is the same signal), naming the check (8 Dec 2026: Trackway sat red on 0.17.0 for nine hours while its fix waited behind the merge freeze; DIPLO now lets a fix to check scripts, tests, workflows or docs merge during the freeze by itself, docs/RELEASING.md in derek/diplo); a ready pull request with a workflow run queued over 45 min with no jobs, or one that failed at startup (`startup_failure`; both mean the checks never ran, so the suggested fix is a re-run or an empty merge of main; 7 Dec 2026); a diplo science draft with no activity for 12 hours (2 days until 7 Dec 2026; any other diplo draft still gets 2 days). Workflow-file changes are no longer special: since 7 Dec 2026 they merge themselves with the `AUTOMERGE_TOKEN` secret, so they are nudged only like any other pull request | tells the coordinator |
| SELF-CHECK | the steward itself looks wrong: no open pull requests in either repository, no idea files read, no Now/Next rows in ROADMAP.md, or the last good report is over 3 h old (missed runs). GitHub not answering at all prints a one-line `STEWARD: SELF-CHECK` and exits | the run looks into it and tells the coordinator what it found and a suggested fix (below) |
| REVIEW | once every 24 h on a quiet hour, and whenever a SELF-CHECK fires | the run asks itself "does anything look wrong, missing or stuck that this report cannot see?" and tells the coordinator only if it finds something |
| BOOKKEEPING | an idea's code name is in a GitHub release title but its file is not marked released | opens the after-ship docs pull request |
| STALLED START | a science thread the steward asked for 12+ hours ago has no pull request yet (2 days until 7 Dec 2026; the item keeps its slot up to 7 days) | tells the coordinator, once a day |
| PROMOTE | fewer than 5 science items on the Next list | opens a roadmap pull request moving the strongest waiting idea up (most hunt evidence, then ROADMAP.md's "Waiting just behind these" order; skips ideas whose `needs:` have not shipped, conditional and shelved ones), one per hour; a science idea gets its `code_name:` in the same pull request (8 Dec 2026) |
| FINDINGS | every idea answering a hunt finding has shipped and at least one shipped switched on (close it; an idea that ships `default: off`, such as Peel in 0.18.0, fixes nothing for a hunter, so its finding stays open; the steward reads which ideas ship off from the `default: off` line of derek/diplo's `tools/transit/configs/*.yaml`, which names the code name; an idea file's `switched_on: <version>` line, added when a later release turns it on, makes it count from that version; 10 Dec 2026). A closed finding is reopened when seen again (the fix did not hold) or when every idea that answered it shipped switched off | `tools/steward.py findings --apply`, one `hunts/` pull request |
| REVISIT | a finding linked to a shelved idea was seen again | tells the coordinator (whether to redesign is its call) |
| NEW IDEA | a hunt finding (`hunts/findings/F-NNNN.md`) is open, seen in 2 or more searches, about DIPLO, and no idea file names it in `findings:` | opens a pull request adding the idea file (one per hour) |

A pull request that is a draft with the `hold` label is parked on purpose and takes no slot (Derek, 9 Dec 2026: Calendar #245, the Kepler reader #237).

"In flight" means a science idea that has not shipped and is on the Now list, has its `pr:` open, is edited by an
open pull request that changes code, cutoffs or tests and is not a release, chore, docs, ci, test or deps pull request
(by its title), or was started by the steward in the last 7 days (until its pull request opens). A science pull
request that adds its own idea file (none on main yet) counts once, by that file.

**Being built, or waiting to ship.** Of the items in flight, the ones whose pull request is marked ready (not a
draft) are built: they wait behind the releases ahead of them (one science change per release) and cost nothing
while they wait. Only the others, still being built, count against the limit of 3. The first line of the report
says both: `2 of 3 science slots in use; 3 more built and waiting to ship`. A waiting item is still in flight, so
it is never started a second time. A thread that keeps a finished pull request as a draft keeps its slot: mark it
ready to free it.
Findings about Transit Trials' own tooling (`gate:` environment, helper script, search script) are not DIPLO ideas.
The same nudge is repeated at most every 12 hours (every 24 for one only Derek can act on). A pull request listed under `ignore` in the state file (`"derek/transit-trials#449"`) is never nudged: the
coordinator adds one it has already handed to Derek. What the steward
started and nudged, and each finding's last seen count, are kept in `/mnt/project-files/steward/state.json`.

## The run, step by step

1. Get both repositories at `main` (a shallow clone is enough): derek/diplo and derek/transit-trials.
2. In the transit-trials checkout run
   `python3 tools/steward.py report --diplo <diplo checkout> --state /mnt/project-files/steward/state.json --update-state`.
   If GitHub does not answer, try once more after a minute; if it still fails, stop quietly (next hour runs again).
3. If the first line starts `STEWARD: SELF-CHECK`, GitHub or a checkout failed twice: tell the coordinator in one message
   (a silent steward looks the same as a quiet one) and stop. If the first line is `STEWARD: quiet`: resolve this thread without a reply and stop. Nothing else.
4. **START.** Send the coordinator the message printed under START, word for word (`tools/steward.py start-message
   docs/ideas/<file>.md --diplo <checkout>` prints it again). It reads "A science slot is free (N of 3 in use).
   Please start a thread titled `<Codename>: <the goal in plain words>` for `docs/ideas/<file>.md`", followed by this
   brief for the new thread (the script's `START_BRIEF` is the copy that is sent; keep the two the same):
   - Read AGENTS.md in DIPLO and here, the idea file, docs/ideas/README.md and docs/RELEASE_NAMES.md. If
     the idea has no `code_name:`, pick one by those rules (one plain word, never a case name).
   - Before building, check the evidence recurs (fix what recurs; nothing tuned to one star), and write the success
     bar into the idea file **before** any grading. Grade on a sealed blind set with pre-declared bars
     (docs/BLIND_TESTS.md here and the fresh blind sets), never on Trackway's or a fresh scorecard's stars.
   - Switch it on only through a new frozen cutoff file and a new shipped config version. Open the pull request as a
     draft, set `pr:` and `status: now` in the idea file, and add the `## Problem`, `## Why it mattered` and `## Fix`
     sections. Mark it ready only when built and graded: that frees its slot, the review and the deep scorecard
     run, and the bot ships it if nothing is worse. One science change per release: it waits in the queue behind the one before.
   - Never poll long runs: wait for pull request notifications. Never hand-merge a diplo pull request while a release
     check is in flight. Give times in Pacific time.
4b. **SELF-CHECK and REVIEW.** For each SELF-CHECK line, find out why with `gh api` and the state file, then tell the
   coordinator what you found and a suggested fix. For REVIEW, answer the printed question honestly: look at what the
   report cannot see, tell the coordinator only if something is wrong, and otherwise say nothing. A billing or
   spending-limit refusal is not a test failure: do not re-run or push again, tell Derek once.
5. **NUDGE.** Send the coordinator one message listing every nudge with its link and reason. For items marked as
   needing Derek, also post one short message in this thread to Derek: what to do, with the link. (Workflow-file
   changes used to be such items; since 7 Dec 2026 they merge themselves.) Never merge, re-run, close or push to a
   pull request yourself.
6. **BOOKKEEPING.** Unless an open diplo pull request already does it, open one docs pull request on a new branch:
   in the idea file set `status: released` and `released_as: X.Y.Z`; move its row from the At a glance table and the
   Now / Next sections of ROADMAP.md to the Released table; add its row to docs/RELEASE_NAMES.md; if a Now slot is
   free, move the top of Next up (one with a `code_name:`; `scripts/roadmap_after_ship.py` does this itself since 8 Dec 2026, so
   open this pull request only when the release bot's own did not appear). Title: `docs: after-ship bookkeeping for X.Y.Z <Codename>`. Run DIPLO's
   `python3 -m pytest -q tests/test_ideas.py` first.
7. **STALLED START.** Tell the coordinator which item, how long ago the thread was asked for, and that no pull request
   has appeared: it decides whether to nudge, restart or drop it.
8. **PROMOTE.** Unless an open diplo pull request already does it, open one docs pull request moving the idea to
   Next: `status: next` and a `code_name:` in its file (a science idea needs one: one plain capitalised word that says what it
   changes, never a case code name or a name already used; diplo docs/RELEASE_NAMES.md; `tests/test_ideas.py` fails without it), a Next row at the bottom of ROADMAP.md's At a glance table, and a line at the end
   of "### Next, in order" (one plain sentence and a [More] link); take it off the "Waiting just behind these" line if
   it is there. Title: `docs: move <title> to Next (steward)`. Tell the coordinator in the same message as anything
   else, so it can reorder.
9. **FINDINGS.** Run `python3 tools/steward.py findings --diplo <checkout> --apply`, then
   `python3 tools/hunt_queue.py check` and `pytest -q tests/test_steward.py`, and open one pull request touching only
   `hunts/` titled `queue: steward closes or reopens findings` (CI scope `queue` merges it). Reopened findings get a
   new idea from the NEW IDEA step in a later hour.
10. **REVISIT.** Tell the coordinator which shelved idea's finding grew, with both counts and the finding's link.
11. **NEW IDEA.** Run `python3 tools/steward.py draft-idea F-NNNN --diplo <diplo checkout>`. Replace the `PLAIN SUMMARY`
   line with one plain paragraph (what goes wrong, what a fix would change; no "discovered", "confirmed" or
   "validated"), and make the title plain. Read the docs/ideas files first: if an existing idea already covers the
   finding, delete the new file and add `findings: F-NNNN` to that idea instead (a shelved one included). Leave
   `status: idea`: the coordinator orders the Next list. Run DIPLO's `tests/test_ideas.py`, then open a docs pull
   request in derek/diplo titled `docs: new idea from hunt finding F-NNNN` (the id in the title stops a second one).
12. Finish: if anything went to Derek, leave this thread open; otherwise resolve it. Do not post summaries for work
   that needs nothing from Derek.

## Rehearsing START

START is the one step that may not fire for days, so it can be rehearsed at any time, on the live repositories:

    python3 tools/steward.py report --diplo <diplo checkout> --rehearse

prints the report as if one slot were free, with the item it would start and the message for the coordinator, under
a first line that says `REHEARSAL, nothing recorded`. A rehearsal never writes the state file and nothing is sent:
do not act on it. The same path is tested offline in `tests/test_steward.py` (a free slot, the message, the state
record, and the started item holding its slot the next hour). First rehearsed 7 Dec 2026: with every slot in use it
named Peel (`docs/ideas/peel-found-signals.md`) as the next start.

The steward never changes how a signal is found, measured or judged: it only starts threads that do, under the
usual rules (AGENTS.md "Never" in both repositories).
