# Which AI model for which task

**Provisional.** This is starting guidance, not a measured result: nothing here has been benchmarked yet. It will be tested against real outcomes once runs record which model did what (see the rule at the bottom).

| Task | Model | Why |
| --- | --- | --- |
| Bulk downloading, file wrangling, mechanical scripts (renaming, format conversion, re-running a fixed script over many stars) | **Haiku 5.5** | Fast and cheap; the work is well specified and checked by the code itself |
| Routine pipeline coding and running searches (a new sample through existing gates, plots, tables) | **Sonnet 5.5** | Good coding at moderate cost; most of a run's hours are here |
| Designing falsification tests, judging verdicts, reviewing someone else's result, writing papers | **Opus 5.5** | The steps where a subtle mistake costs most: deciding what would prove a find wrong, and whether it did |
| Independent second opinion that tries to knock down a candidate | **Fable 5.2** | A different model, given the data but not the conclusion, is less anchored on the first answer |

## What we have seen so far

- **Fable 5.2** ran the independent falsification pass on TIC 38699429.01 ([`cases/TTC-0007/falsify/REPORT.md`](../cases/TTC-0007/falsify/REPORT.md)). It found nothing the other runs had missed. It did catch a framing issue: its "under 1%" and TRICERATOPS's "about 7%" false-alarm figures answer different questions (not planet-sized at all, versus a planet around an unseen companion star). That is now explained in the README.
- **Fable 5.2** also wrote the method audit ([METHOD_AUDIT.md](METHOD_AUDIT.md)) and the referee-style review of both paper drafts (kept outside the public repo with the drafts) on 27 Nov. The review found two things earlier runs had missed: NASA's full-frame report had already detected TIC 38699429.01 (our pages said it never had), and one sensitivity test of the TIC 300560295 orbit had not moved at all. Both led to rule changes (lessons 8 and 32-34 of the process guide). Commits that day were split between Fable 5.2 (reviews, papers, case follow-ups, website art) and Opus 5.5.
- Still a handful of runs. They say nothing yet about which model is better at which step; the comparison waits for model ids in the verdicts table.

(Disclosure text for the website and Zenodo: [AI_DISCLOSURE.md](AI_DISCLOSURE.md).)

## Rule: record the model

So this guidance can be tested later, every run records the model that did the work:

- **Verdicts table:** add it to `code_version` when you open the run, e.g. `vd.Run(sample=..., code_version='srch4.py@sha1:abc123;model=claude-sonnet-5-5')`. (The table has no separate model column yet; when it gets one, use that.)
- **Provenance file:** `provenance.write(..., model='claude-sonnet-5-5')` ([`tools/provenance.py`](../tools/provenance.py)).
- Use the exact model id (`claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`, `claude-fable-5-2`), or `human` for work done by a person.
- If a run switches models part-way, open a new `vd.Run` for each part.

Once a few runs have this, compare per model: how often its candidates later died in falsification, how often its gate code passed the go-red tests the first time, and how many verdicts were superseded.
