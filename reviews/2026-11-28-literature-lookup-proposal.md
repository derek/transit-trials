# Literature look-ups before calling a find new (28 Nov 2026)

**Result:** every novelty miss the project has recorded so far slipped past the automatic list check (TOI, CTOI, TCE, NASA full-frame reports) and was caught later by a look at the literature or a published catalogue, so a literature look-up is now a required step before a case first calls anything new (PROCESS_GUIDE lesson 35, SHARING step 1). It can only find reasons a claim is *not* new: "nothing found" is *unmeasured*.

This note summarises a study Derek asked for: should an AI "deep research" step (many web and literature searches, written up as a cited report) become part of the flow? This PR changes only the docs. Nothing in `tools/` changed.

## What went wrong before

- The 10.29-day dips of TIC 300560295 had been listed three times: a 2020 eclipsing-binary paper, ExoFOP's community list (2019) and the DTARPS-S survey ([TTC-0006](../cases/TTC-0006/REPORT.md)). An ADS full-text search on the bare TIC number found them.
- Two of the four "new" eclipsing binaries of 24 Nov were already in the IJspeert 2021/2024 catalogues.
- A hot-subdwarf slice missed a published HW Vir binary because only two tables of a paper were read (PROCESS_GUIDE step 8b).
- Two references typed from memory were wrong until ADS caught them (lesson 22).

The misses cluster on star finds (binaries, triples, subdwarfs), where "already known" means scattered papers and catalogue tables, not one list.

## What the evidence says about AI research agents

- About 1 in 5 citations from the leading deep-research products does not support the claim it is attached to ([DeepResearch Bench, Du et al. 2025](https://arxiv.org/abs/2506.11763)), and 3-13% of cited web addresses never existed ([Rao et al. 2026](https://arxiv.org/abs/2604.03173)).
- Novelty verdicts from language models flip with the wording of the prompt: up to 52.6 points of accuracy and a quarter to a third of verdicts ([Sternlicht et al. 2026](https://arxiv.org/abs/2610.02022)).
- An astronomy literature assistant that reads abstracts only found 29% of the relevant papers in its top 50 ([pathfinder, Iyer et al. 2024](https://arxiv.org/abs/2408.01556)); the TIC 300560295 prior work was in paper text and tables.
- Professional TESS teams (TFOP, Planet Hunters TESS, the T16 Planet Hunt, the TESS eclipsing-binary catalogues) define "new" by catalogue lists and describe no systematic literature search; none uses an AI literature agent as a check. Even the lists miss things: 18 of Planet Hunters TESS's 90 "new" candidates were already NASA detections ([Eisner et al. 2021](https://arxiv.org/abs/2011.13944)).
- Multi-agent research uses about 15 times the tokens of a chat ([Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)).

## Proposal (in order)

1. **This PR:** write the literature look-up into the process guide (lesson 35, steps 1 and 9) and the sharing steps, and fix the rows that still said NASA's full-frame reports are checked by hand (`known.ffi_check` reads them since 27 Nov).
2. **Next, a scripted look-up** `known.literature`, information only: ADS full text on the TIC number and every other name of the star, SIMBAD references, an all-catalogue VizieR cone search, `lc.vsx_cone`, and the Prša, Kostov and IJspeert binary catalogues. Its fail-on-purpose test is TIC 300560295. It enters as information only; letting it rule anything out is a testing-flow PR.
3. **Then a trial AI research pass** on a few cases only (each case before its first "new" claim, and a repeated run before sharing any Strong candidate), with: references counted only with a bibcode, DOI or arXiv id that resolves; numbers from it treated as leads and re-read from the source; a frozen, versioned prompt; the trace in `provenance.json`; a token cap per run. Not per signal: that is hundreds a day and too costly.

The volumes behind these choices come from the 24-27 Nov runs and are estimates.
