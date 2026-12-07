# Hunt queue

What the hourly hunts and the hunt threads work on: one small file per job, hunch and suggested test improvement.
It replaced the old ledger (one ~300 KB file in the project folder that every hunt read and edited) on 6 Dec 2026, the
same way DIPLO's numbered roadmap became Now / Next plus one file per idea. Every change has history and goes through a
pull request, two hunts can no longer overwrite each other, and a hunt reads about 2 KB instead of 300 KB.

Tool: `python3 tools/hunt_queue.py` ([tools/hunt_queue.py](../tools/hunt_queue.py)). Rules for hourly runs:
[ops/hourly/RUNBOOK.md](../ops/hourly/RUNBOOK.md).

| Folder | One file per | Statuses |
|---|---|---|
| `queue/Q-NNNN.md` | search, slice or follow-up to run | open, running, done, dropped |
| `hunches/H-NNNN.md` | hunch lead: HUNCH, TEST and HELD UP IF (written before anyone tests it) | open, running, done (with a verdict), dropped |
| `findings/F-NNNN.md` | weakness in a test or step that a hunt measured, with every search that saw it | open, fixing, done, dropped |
| `claims/C-NNNN.md` | a run's claim on a curiosity (the curiosities are in `site/content/curiosities.yaml`) | |
| `archive/` | the retired ledger, word for word, including its Done list and review log | frozen |
| `REVIEW_LOG.md` | one line per nightly queue review | append only |

There is no "Done" list to keep by hand: `python3 tools/hunt_queue.py done` builds it from `searches/TTS-*/README.md`.
`python3 tools/hunt_queue.py overview` prints the queue, open hunches and findings seen twice on one page; the nightly
backup writes it to `ops/hourly/QUEUE.md`, which Astrobot's What's-next page reads.

## Fields

Every file starts with YAML front matter, then the text of the job in plain words (the old ledger line, word for word,
for everything moved over on 6 Dec 2026).

**Queue** (`queue/`): `id`, `title`, `status`, `slot` (`rerun` = re-run of old discards, `follow-up` = a named star or
lead, `queue` = a new search, `nasa-leftovers`), `who` (`hourly`, or `thread` for work too big for an hour), `size`
(small / large), `priority` (lower runs first; the nightly review moves it), `blocked_by` (any text here means hourly
runs skip it, the old "Waiting" list), `added`, `claims` (`<UTC> <session>`, newest last), `search` (the TTS that did
it), `result` (one line).

**Hunches** (`hunches/`): `id`, `also` (other ids the same line covered), `status`, `size`, `raised_by` (TTS-NNNN),
`name`, `added`, `claims`, and once tested `verdict` (held up / did not hold up / inconclusive; when in doubt it is not
"held up"), `tested_in` and `astrobot` (pending until Astrobot posted the follow-up, then posted).

**Findings** (`findings/`): `id`, `title`, `status`, `gate`, `seen_in` (every search that measured it), `seen_count`,
`fix` (the DIPLO idea file, roadmap item or PR once a fix is under way). The coordinator starts a fix when
`seen_count` reaches 2, or sooner when one run's cost to real planets is clear (RUNBOOK section 3b). A new run that sees
the same weakness adds its numbers with `hunt_queue.py seen F-NNNN --search TTS-NNNN --note "..."` instead of starting a
new file.
The hourly steward ([../docs/STEWARD.md](../docs/STEWARD.md)) keeps findings and DIPLO's idea files in step: an idea
answers a finding by listing it in `findings:`. When a finding is seen twice and no idea answers it, the steward opens
one. When every idea that answers it has shipped, it closes the finding (`status: done`, `fixed_in`, `fixed_at_count`).
A closed finding that a later hunt adds to with `seen` is reopened (`reopened: <version>`): the fix did not hold, and
the steward opens a new idea for it.

## Claiming

A hunt claims a file with `python3 tools/hunt_queue.py claim ID --session <session id> --pr`. That opens a small pull
request titled `claim: ID (session)` which sets the file to `running` and adds the claim; it touches only `hunts/`, so
CI checks just these files (scope `queue`, about a minute) and merges it. `next` skips files with an open claim pull
request, and if two runs claim the same file at once the lower pull request number wins (the other closes its own).
A `running` file whose newest claim is more than 3 hours old is free again. The hunt's results pull request then sets
the file to `done` with `hunt_queue.py finish` (after `git pull --rebase origin main`, so the claim is in its copy).

Threads that take a queue item do the same, or claim it inside their own pull request with `claim ID --session <id>`
(no `--pr`).
