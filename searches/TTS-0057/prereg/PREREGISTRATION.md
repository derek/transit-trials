# Blind test of the vetting pipeline: pre-registration

Written 28 Nov 2026, before any star was drawn. The sample is drawn with a random seed taken from the
SHA-256 hash of this file, so this file cannot be changed after the draw without changing the draw.
Nothing about the method, the sample rules or the pass marks below may change once the sample exists.
Any change after that is listed in `DEVIATIONS.md` with a date and a reason, and the result is reported both ways.

## Question

When our vetting pipeline is handed a dip signal and not told what it is, does it sort real planets from
false positives (eclipsing binaries, blends with a neighbouring star, signals from another star) better than
chance, and how often does it get it wrong in each direction?

## Method under test (frozen)

- Code and cutoffs: repository `derek/transit-trials`, commit `98dc7a9` (main on 28 Nov 2026, 08:25 UTC).
  The run checks out `tools/` and `calibration/` from exactly that commit into a separate folder and imports
  only from there. Later changes on main (deep_tests_v6, v7, ...) are not used.
- Cheap gates: `calibration/periodic_gates_v6.yaml`. Deep tests: `calibration/deep_tests_v5.yaml`
  (pixel test, star density, transit shape, LEO-Vetter, the three Gaia rule-out tests, and TRICERATOPS as the
  mean of 20 runs on every signal that no kill test ruled out).
- Signal judged: the catalogue period of the star's TOI, given to `vet.measure` as the starting period
  (it re-fits period, mid-time and duration, and checks period ratios up to 10, as it does for any search peak).
- Gates left out, and why: `G0_stat` (search score above the noise cutoff: a detection test, and a given
  signal has no search score) and `G0b_known` / `G0b_tce` (already on a NASA list: every star here is a TOI,
  so this would fail them all). No other gate or test is left out.
- Deep tests run on every signal that no cheap gate failed (also when a cheap gate was unmeasured), so a deep
  test can still rule it out.
- Secondary, information only: the ordinary blind search (`periodic.search`) also runs on each star, and we
  record whether it finds the catalogue period (within 0.3%, or at 2x or 1/2x).

## Sample (rules fixed before the draw)

Source: the settled-TOI answer key of the vetting-test study (`searches/TTS-0011/data/answer_key.csv`, TOI list
fetched 26 Nov 2026), checked against the live TOI list on the day of the draw.

A star is eligible only if all of these hold:

1. It is in the study's **held-out half** (`split == holdout`). The other half was used to set cutoffs.
2. Its TOI's disposition is **CP or KP** (counts as a planet) or **FP** (counts as a false positive).
   False alarms (FA) are left out. The disposition in the live TOI list on the draw day must agree.
3. It has **exactly one TOI** in the live TOI list (no multi-planet or multi-signal stars).
4. Period between 0.5 and 100 days, with a mid-time and duration in the list.
5. The vetting-test study measured it (a `vet.snr` row that is not unmeasured in verdicts run
   `2026-11-26_toi-answer-key-vetting-study_7e83d5`), which means a TESS-SPOC full-frame light curve exists.
6. It has **never been used** by any other calibration, scorecard or check. Excluded are stars that appear in:
   any verdicts-table run other than the study's own two runs and the Gaia rule-out runs (see "Known
   contamination"); `tests/vetting_known_answers.json`; every TIC list in `searches/TTS-0013/data/` and
   `searches/TTS-0053/data/`; `searches/TTS-0043/data/feasibility.jsonl`; the 300-star answer key of the method
   audit's scorecard work (`answer_key_small.jsonl.gz`, branch `claude/project-thread-nhob8y`); and every
   `cases/*/case.yaml`.

Draw: 20 planets and 20 false positives, drawn at random (numpy `default_rng`, seed = first 16 hex digits of
this file's SHA-256 as an integer) from the eligible stars sorted by TIC, then shuffled together and given
blind ids BT-01 to BT-40. False positives are not stratified by kind; results are reported by kind.

## Keeping it blind

- `scripts/pick_sample.py` writes two files. `data/sample.csv` (in the repo) holds only the blind id, TIC, and
  the TOI's period, mid-time, duration and depth: no TOI number, no disposition. The **answer key**
  (`answer_key.json`: blind id, TOI, disposition, kind, plus a random salt) is written only to the project folder
  (`/mnt/project-files/blind-test/TTS-0057/sealed/`), never to the repo. Its SHA-256 is committed in
  `prereg/HASHES.txt` before the run.
- `scripts/run_blind.py` reads `data/sample.csv` and nothing else about the stars. It never opens the key, the
  TOI list's disposition columns or the answer-key file of the vetting-test study.
- `scripts/score.py` is committed before the run. It is the only code that opens the key. It refuses to score
  unless the key's hash matches `HASHES.txt`, every star has a result, and every result was made with commit `98dc7a9`.
- Nobody looks at per-star results before all 40 are done. Progress is reported as a count only.
- What blindness does and does not mean here: the labels are public on ExoFOP, so this is not secret from
  the world. It means the method was frozen before the stars were chosen, the stars were chosen by a rule
  and a seed nobody picked, and the code that judges them cannot see the answers.

## Final call per signal (fixed)

- **Ruled out**: any cheap gate fails, or the deep tests' overall verdict is fail (a kill test or Gaia rule-out test failed).
- **Strong candidate**: no fail, every cheap gate and every kill test passed, and the mean TRICERATOPS FPP is under 0.015.
- **Vetted**: no fail, every cheap gate and every kill test passed, FPP 0.015 or more (or TRICERATOPS unmeasured).
- **Not settled**: no fail, but at least one cheap gate or kill test is unmeasured.
- A star whose run crashed or whose data could not be fetched is **Not settled** (unmeasured). It is retried
  once at the end of the run; it is never dropped from the denominator.

"Kept" means Vetted or Strong candidate. "Caught" means Ruled out. Not settled counts as neither: it never helps a score.

## Pass marks (fixed)

| # | Criterion | Pass mark |
| --- | --- | --- |
| C1 | Separates the two groups: (planets kept / 20) minus (false positives kept / 20) | 95% interval (Newcombe, from Wilson intervals) above 0 |
| C2 | No false positive reaches Strong candidate | 0 of 20 |
| C3 | Purity: share of planets among everything kept | at least 75% (in this 50/50 mix) |
| C4 | Planets kept | at least 14 of 20 (70%) |
| C5 | False positives caught | at least 10 of 20 (50%) |

**The pipeline passes the blind test if C1 and C2 both pass.** C3 to C5 are scored and reported pass or miss
each; they say how well it sorts, not whether it beats chance. Every fraction is quoted with its 95% Wilson
interval. With 20 per group these intervals are wide (about plus or minus 20 points), which will be said plainly.

## Also reported (no pass mark)

- Every star's call, with the test that decided it, after unblinding.
- The same table with the three Gaia rule-out tests switched off (see "Known contamination").
- False positives by kind (off-target / on-target or eclipsing binary / unspecified) and whether the
  disposition came from ground follow-up.
- Blind-search recovery: how many of the 40 catalogue signals the ordinary search finds on its own.
- TRICERATOPS FPP and NFPP, mean and range of the 20 runs, for every star it ran on, with the line
  "assumes the dip is real and a typical target".
- Run time per star.

## Known contamination (stated before the draw)

The held-out half has been used once before, but only by Gaia tests: the two Gaia vetting gates were scored on
it once (26 Nov, `searches/TTS-0011`), and the Gaia rule-out tests were scored on it (27 Nov, `searches/TTS-0039`),
where one limit was changed after a held-out planet (WASP-18 b) failed. No light-curve, pixel, density, shape,
LEO-Vetter or TRICERATOPS setting was set on these stars. To show how much this matters, the result is also
reported with the Gaia rule-out tests switched off. The vetting-test study also reported that the gate set of
26 Nov failed many TOI planets in both halves, which led to later gate fixes; this is a general lesson about
planets, not a fit to these stars, but it is named here so a reader can weigh it.

The 50/50 mix is artificial. In a real search most signals are not planets, so purity (C3) in real use would be
lower than here. This test measures how the pipeline sorts, not how often a real search's survivors are planets.

## How it runs

In the cloud, one job, one star at a time, each star in its own process, its result saved before the next star
starts (a machine ran out of memory on 27 Nov), restartable. Results go to
`/mnt/project-files/blind-test/TTS-0057/run/`. Verdict rows go to the shared table with sample
`blind-test-TTS-0057` and `data_kind = control` after the run finishes and before unblinding.
