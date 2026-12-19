# Claude-written text on the Platform credit

> **OFF since 19 Dec 2026 (Derek).** `tools/platform_llm.py` makes no API call unless `PLATFORM_LLM_ON=1` is set; without it
> it exits 5 and says so. Write-ups and the nightly queue review are then written in the session (plan tokens) or skipped.
> To turn it back on, set `PLATFORM_LLM_ON=1` in the session's environment (or revert this note's PR).

In plain words: the scheduled jobs used to spend Derek's plan tokens on two kinds of writing. Now Haiku
(`claude-haiku-5-5`) does that writing through the Claude API, which is paid from the separate Claude Platform
credit. Searching and vetting did not move: they still run in the scheduled sessions.

| Job | What moved | How |
| --- | --- | --- |
| Nightly hunt-queue review (9:41 PM PT) | The whole review | `python3 tools/platform_llm.py queue-review --apply --pr` (the old `ledger-review --apply` runs it too since 6 Dec 2026) |
| 4-hourly search | The topic intro, the search README and the closing message | `python3 tools/platform_llm.py writeup --kind intro\|readme\|closing --input FILE...` ([runbook section 0c](../ops/hourly/RUNBOOK.md)) |

What did not move, and why: choosing a target, running the search and judging the result need a model that
works through the files and tools, so they stay in the scheduled session.

## Rules the code enforces
- **The model never rewrites a queue file** (since 6 Dec 2026). It answers with moves (id, Q or W, the id it goes
  after, reason); the script changes only that file's `priority` and `blocked_by`, never moves running, done or thread
  items, skips bad ids and positions, appends to `hunts/REVIEW_LOG.md` and opens one PR touching only `hunts/`. Stale
  claims (running over 3 hours) are flagged.
- **Before 6 Dec 2026: the model never rewrote the ledger.** It answers with a list of moves (line id, section, position, reason). The
  script applies them, never moves a `CLAIMED` line, skips any bad id or position, and writes only if the set of lines
  is unchanged except for a note in front of each moved line. It re-reads the ledger right before writing and again
  10 seconds later, keeps 14 backups in `/mnt/project-files/hourly-searches/backups/`, and waits for the `RUNNING` lock.
  Without `--apply` it shows the plan and writes nothing.
- **Write-ups may only use numbers from the input files.** The tool exits 3 and lists any other number and any banned
  word (discovered, confirmed, validated). A failed API call is never treated as an answer.
- The word rules, tier names and "result first" are in the prompt (`HOUSE_RULES` in `tools/platform_llm.py`).

## Key and cost
- The key is read from `ANTHROPIC_API_KEY`, else the file `/mnt/project-files/.secrets/anthropic_api_key`. It is
  never committed, printed or put in a prompt. It expires about 2 Jan 2027 (reminder set for 30 Dec 2026).
  An environment variable in the cloud environment settings also works, but then every session in that environment can read it.
- Haiku 5.5 costs $0.10 per million words read and $0.50 per million written. A nightly review reads about 20,000
  words, so well under one cent a night. Every call is logged (token counts only) to
  `/mnt/project-files/hourly-searches/platform_usage.jsonl`.
- The Message Batches API (half price) is not used: each job is one request, so it would save a fraction of a cent and add waiting.
- The scheduled session's network must reach `api.anthropic.com`.
