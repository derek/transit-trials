# AI disclosure statement

Paste-ready text for Zenodo records, posts and any other write-up. It follows the five things the
[CASRAI AI disclosure guide](https://casrai.org/guides/ai-disclosure-statement-examples) asks for: the tool and
its maker, the version, what it did, who is accountable, and how the output was checked. The website version is
the [AI disclosure page](https://derek.io/transit-trials/learn/ai-disclosure/) (it never names a person; Zenodo
records do carry Derek's name as author).

## Short version (Zenodo "Notes" or "Additional description")

> **AI disclosure.** The analysis in this record was carried out by Claude, an AI system made by Anthropic
> (model: `<MODEL ID>`; analysis toolkit: DIPLO `<VERSION>`), between `<START DATE>` and `<END DATE>`. Claude wrote
> and ran the code that downloads public data and searches it, ran the vetting tests, and drafted the text.
> Derek Gathright (project lead, not a professional astronomer) set the questions and rules, reviewed the
> results, and is responsible for this record. Results were checked with frozen pass/fail cutoffs set from
> upside-down (null) runs, blind tests with sealed answers, a scorecard of known planets and planted fakes that
> must not get worse, toolkit release checks, and comparison with published catalogues and the literature. The
> signal described is a candidate, not a confirmed or validated result, and has not been peer reviewed. Exact
> model ids, code versions and input hashes are in `provenance.json` in the project repository
> (https://github.com/derek/transit-trials).

## How to fill in the blanks

- `<MODEL ID>`: from the `model` field of the case's search `provenance.json` (or `code_version` in the verdicts
  table). If several models worked on the case, list each. Never guess.
- `<VERSION>`: the DIPLO version in `requirements.lock` or `provenance.json` `packages` at the time of the run.
- Dates: the first and last run that fed the record (`utc` in `provenance.json`).
- Keep the words "candidate" and "not peer reviewed". Do not write "discovered", "confirmed" or "validated".

## Longer version (README or paper acknowledgements)

> Claude (Anthropic) performed the data retrieval, light-curve and astrometric searches, vetting tests, figures
> and first drafts of the text for this work, under the direction of the project lead, who reviewed every result
> and takes responsibility for the content. No result was accepted on the AI's say-so alone: pass/fail cutoffs
> are frozen before use and never loosened to admit a candidate; a missing or failed measurement counts as
> "not measured", never as a pass; changes to the method must keep a scorecard of known planets, planted fakes
> and upside-down false alarms the same or better; and the search code is run on blind sets whose answers were
> sealed beforehand. Each candidate is compared with NASA's TOI, CTOI and TCE lists and the literature, and a
> failed look-up is not treated as evidence that a signal is new.

## Keeping it true

The site page reads its model table from the `provenance.json` files at build time. If the way the project
uses AI changes (a new tool, a person reviewing differently, a new kind of check), update this file and
`site/templates/ai_disclosure.html` in the same PR.
