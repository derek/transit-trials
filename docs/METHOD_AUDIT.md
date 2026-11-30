# Method audit: where we could be fooling ourselves

Audit date: 27 Nov 2026. Scope: the whole discovery and falsification method (this repo at `c948399`, the shared verdicts table read on 27 Nov 2026 with 466,330 rows, and the hourly-search ledger). This is a review of reasoning and statistics. It is not a code review, and it changes no gate, cutoff or verdict. Every fix below is a proposal.

## Plain-language summary

The method is careful in the places most projects are careless: cutoffs are frozen, every gate has been made to fail on purpose, outages never count as a pass, and noise levels come from upside-down copies of the real data. The strongest candidate, TIC 38699429.01, is not a statistical fluke: its search score is about 127 against a noise ceiling of about 26.

The weak spots are subtler. They share one theme: **we measure the cost of being too strict much better than the cost of being too lenient, so over time the method is pushed toward leniency without anyone deciding that.**

The five things that matter most:

1. **The scorecard can see lost planets but is nearly blind to new false alarms.** Its false-alarm test uses 100 stars, taken from the same stars the cutoffs were set on. A change that made false alarms ten times more common would still score "0" more than a third of the time.
2. **Tests get fixed when they give an unwelcome answer on a star we like.** Three test changes were triggered by TIC 38699429 or by known planets failing. Each fix was reasonable, but nobody goes looking for bugs when a test gives the answer we hoped for.
3. **The "chance it is a false positive" number is not stable.** For TIC 38699429.01 the same calculator has given 7.5%, 11%, 17%, 19% and 34% in different runs. The website and README quote the lowest.
4. **A cutoff set at "the single highest noise score" is itself a noisy number.** One star moved a slice's cutoff from 14.9 to 26.3. This is also where the open question about upside-down copies belongs, and it has a clean answer (finding 4).
5. **Upside-down data only imitates noise that is as likely to go up as down.** Instrument effects that make dips but not bumps are not covered, and the single-dip candidate TIC 193980106 sits only 28% above its noise ceiling.

None of these overturns a current result. Several mean that a future survivor would deserve less trust than the process currently implies, and finding 3 should be settled before the TIC 38699429 paper is submitted.

## Status of the fixes (updated 29 Nov 2026, evening)

Derek asked for all of these to be fixed. This table is kept current as the fixes land.

| # | Finding | Status |
| --- | --- | --- |
| 1 | One-sided scorecard | Fixed: three new scorecard lines ([searches/TTS-0055](../searches/TTS-0055/README.md)). An answer key of 300 settled small TOIs (development half: 52 of 87 planets kept, 38 of 69 false positives caught by the cheap gates; a locked half printed only by `scorecard.py --locked`); upside-down signals of six searches the cutoff was not set on (0 of 575 pass); realistic fakes. A change that passes more of everything now shows its cost |
| 2 | Tests fixed after an unwelcome result | Rule added to AGENTS.md; existing cases listed in [MOTIVATED_BY.md](MOTIVATED_BY.md). Before/after scoring on false positives waits for finding 1 |
| 3 | Unstable false-positive probability | Fixed for TIC 38699429.01: 20-run result (1.4%, range 1.1-1.7%) on the case page and README, "under 1%" removed, history kept. The toolkit now averages 20 runs and no longer drops the background-star scenarios (`deep_tests_v5`, PR #114, merged 27 Nov) |
| 4 | Cutoff from one extreme value; copies in the null | Fixed in the toolkit: one shared rule for copies and for the two search scores (`pipeline.candidate_rows`), used for real and upside-down runs alike, and a shared cutoff function that can only raise the frozen cutoff (`pipeline.null_cutoffs`). Starspot-echo gate merged (`periodic_gates_v6`). Not changed: the cutoff is still the highest upside-down score. Across 1,406 upside-down stars only three signals pass every gate but the score, too few to fit a tail, so the honest statement is the bound in [TRIES.md](TRIES.md), and a candidate near the cutoff needs the held-out check |
| 5 | Upside-down null covers symmetric noise only | Partly done. Wording fixed on the TIC 193980106 page (28% margin stated). A count from the single-dip search ([searches/TTS-0056](../searches/TTS-0056/README.md), section 4): after every gate, stars with a one-off dip do not outnumber stars with a one-off bump (6 against 4 at score 12 or more; 3 against 2 above 15, and two of those 3 dips are real eclipses). So no sign of many dip-only false alarms, but the counts are too small to exclude a few. Dips also do not coincide across stars on a camera more than bumps do (section 4). A dips-stay-dips null for single events is designed there (control light curves from the pixels just outside the aperture) and not built: toolkit changes are frozen until the DIPLO switch (Derek, 29 Nov) |
| 6 | No count of tries; no held-out gate | Fixed, first step: [TRIES.md](TRIES.md) counts every search and its upside-down false alarms (`tools/tries.py`), and the held-out check `holdout.split_half` runs on every candidate that reaches the deep tests (`deep_tests_v6`). It is shown and cannot change a verdict yet; Derek decides whether it may hold a candidate back or rule one out once it has been scored **Scored 29 Nov** ([searches/TTS-0056](../searches/TTS-0056/README.md), section 5) on 135 settled TOIs and their upside-down twins: a pass is trustworthy (noise passes 2 of 405 times, real signals 84 of 135), but a fail is not (20 of 135 real signals, 11 known planets among them, are called missing, because a period fitted on one short half drifts across a long gap). It stays record-only; the repair and a re-score wait for DIPLO |
| 7 | Over-strict rejections never revisited | Done. Rule added to AGENTS.md. All 330 affected signals (116 stars) were searched and judged again with today's gates ([searches/TTS-0056](../searches/TTS-0056/README.md), section 2): 47 are found again, none passes (nearly all are below the search-score cutoff). No candidate was lost to the two over-strict checks in these samples |
| 8 | Fakes too tidy | Fixed: `inject.physical_draw` and `inject.transit` plant limb-darkened fakes at any crossing point, mostly small; the deep scorecard has two lines for them. Box fakes kept for comparison |
| 9 | No error ranges | Rule added to AGENTS.md; the scorecard table now prints a 95% range beside every count |
| 10 | Re-tests are chosen, not sampled | Done for the two run-1 leads ([searches/TTS-0056](../searches/TTS-0056/README.md)): both pass today's cheap gates. TIC 167088080 then fails LEO-Vetter. TIC 289623211 passes every measured deep test with a false-positive probability of 9.5% (20 runs, range 8.9-10.0%): not ruled out, not strong, an unconfirmed signal. Two stars is not a sample; the random draw is finding 7's re-vet |
| 11 | Star timing false-alarm rate | Measured on round 2's fakes ([searches/TTS-0056](../searches/TTS-0056/README.md), section 3): taking each of 507 noise-only fakes on 43 stars as if it were real, none beats its star's other fakes by 5 times, or even by 3 (under 0.6%; 4 of 507 beat them by 2). Round 1's 280 stars were not re-run: their fakes were not kept |
| 12 | Holdout spent | Noted here; next holdout is TOIs settled after 26 Nov 2026. `giant_gates_v1` (27 Nov) was registered before scoring, which is the right pattern |
| 13 | Record-keeping | Partly fixed: upside-down signals that pass every gate but the score are now recorded (`Recorder.null_survivor`), so the false-alarm count is one query. Old rows without a model id stay as they are |

## Ranked findings

| # | Trap | Matters | Affects |
| --- | --- | --- | --- |
| 1 | Scorecard is one-sided and scored on the stars it was tuned on | High | every future gate change |
| 2 | Tests fixed after an unwelcome result on a favoured star | High | TIC 38699429.01, toolkit gates |
| 3 | False-positive probability is unstable and the lowest value is quoted | High | TIC 38699429.01 paper, site |
| 4 | Cutoff = one extreme value; per-slice cutoffs; copies in the null | Medium-high | every hourly run |
| 5 | Upside-down null covers symmetric noise only | Medium-high | single dips, comets, TIC 193980106 |
| 6 | No project-wide count of tries; held-out data is not an enforced gate | Medium | any future survivor |
| 7 | Ruled-out signals are never revisited when a gate proves too strict | Medium | completeness, "clean negative" claims |
| 8 | Planted fakes are easier and tidier than real planets | Medium | all completeness numbers |
| 9 | Small counts quoted without error ranges | Low-medium | reports, PR decisions |
| 10 | What gets re-tested is chosen, not sampled | Low-medium | re-vet success rates |
| 11 | Star timing cases: "5 times the largest of 12 fakes" has no known false-alarm rate | Low-medium | the four triple-star cases |
| 12 | The held-out half of the answer key has been used once | Low | future Gaia gates |
| 13 | Record-keeping gaps in the verdicts table | Low | later audits |

---

### 1. The scorecard is one-sided, and it is scored on the stars it was tuned on

**The trap.** "Never get worse" is only as good as what the scorecard can see. Today it sees completeness (planets kept) clearly and purity (false alarms let through) barely at all. Every gate change is therefore judged by a referee that notices only one kind of mistake.

**Evidence.**
- `null_false_alarms` (fast tier) replays the gates on the same 500 upside-down stars whose maximum set the cutoff (`periodic_gates_v4.yaml`: "the highest SDE of any upside-down signal that passes every other gate"). With the comparison `>`, that metric is 0 by construction. It can only move if a gate other than the cutoff is loosened.
- `deep_null_false_alarms` uses the first 100 stars of that same list (`tools/scorecard.py`, `NULL500[:n_null]`). A count of 0 in 100 only shows the false-alarm rate is below about 3% per star (95% confidence). If a change raised the true rate from 0.1% to 1% per star, the scorecard would still read 0 with probability 0.99^100 = 37%.
- The only real false positives in the scorecard are 5 settled TOIs in `tests/vetting_known_answers.json` (10 cases: 5 planets, 5 false positives), and those go only through the two Gaia gates. No known eclipsing binary or blend is run through the periodic gates, apart from 4 synthetic cases.
- Meanwhile the completeness side has 24 TOIs, 60 real-star fakes and 15 synthetic planets, and every recent gate PR raised one of those (TOIs passing 12 → 16, fakes passing 36 → 42).
- The 24 TOIs and the null stars are the run-2 sample, the same stars each fix was developed and debugged on. Four fixes in a row (PRs #38, #41, #44, #53/#55) were each motivated by a specific TOI in that list failing. The scorecard is now a training set, not a test.
- The ratchet locks in luck. 42 of 60 has a 95% range of 58-80%; 16 of 24 has 47-82%. A change that gains one fake by chance raises the bar for good; a sound change that loses one by chance is blocked.

**How much it matters.** High. This is the mechanism by which the gates can drift lenient while every PR shows a green table. It has not visibly happened yet: pooled over all toolkit runs in the verdicts table, 1,173 upside-down signals on 1,703 null stars were vetted and none passes every gate. But that pooled check is not part of the scorecard, so nothing would flag it if it changed.

**Proposed fix.**
1. Add a purity tier: run the periodic gates on 100-200 settled false-positive TOIs (the vetting study already has 990 with dispositions) and count how many are rejected. Direction: more is better.
2. Replace the 100-star null with the pooled null from every toolkit search (about 1,700 stars today, growing hourly), scored on stars the cutoff was not derived from.
3. Split the scorecard stars once into a development half and a locked half (by hash of TIC, as the vetting study did). PRs see the development half. The locked half runs weekly and on request, and its numbers are reported, never used to pick between variants.
4. Judge changes by paired comparison on the same fakes (which fakes flipped each way) with a stated tolerance, not by a strict ratchet on a count.

### 2. Tests get fixed after an unwelcome result on a star we like

**The trap.** When a test rejects a favoured candidate or a known planet, we investigate, find a real flaw, and fix it. When a test passes the favoured candidate or rejects a signal nobody cares about, we do not investigate. Each fix is defensible; the sum is a method bent toward the answers we expected. Statisticians call this the garden of forking paths.

**Evidence.**
- `deep_tests_v2.yaml`: the shape test was changed because "on TIC 38699429 a difference of -0.0 vs +0.2 between two MCMC runs flipped fail/unmeasured". The new rule (fail only if a large body fits better by more than 9) was set after seeing that star's value.
- Process guide, known issues: the pixel test "wrongly put the dip on a star 59 arcseconds away" for TIC 38699429; the registration was then rewritten and the candidate came back on target.
- `periodic_gates_v5`, the masked flatness fix and the two starspot fixes were each triggered by named known planets failing (TOI-2441.01, TOI-7709.01, TOI-2267, GJ 367 and GJ 806).
- In the other direction there is no recorded case of a gate being tightened because a known false positive passed, except the period-ratio list in run 3.
- The ledger's open question has the same shape: the rule about copies in the null was noticed because of what it does to one specific signal (finding 4).

**How much it matters.** High for the flagship candidate's write-up, because two of its deep tests were modified with that star in view. The detection itself is not in question.

**Proposed fix.**
1. Add a `motivated_by` field to each calibration file and state the rule in AGENTS.md: a star that motivated a change to a test cannot be cited as passing that test on its own evidence. It needs the pre-change result reported next to the post-change one.
2. For TIC 38699429.01, show in the paper the shape and pixel results under both versions, and say which change was made after seeing the star.
3. Balance the scrutiny: for every fix triggered by a planet failing, run the same before/after on the settled false positives (finding 1, fix 1) and report how many more now pass.
4. Blind the next adversarial pass: give the reviewing model the survivors mixed with an equal number of known false positives and known planets, unlabelled.

### 3. The false-positive probability is unstable, and the lowest value is the one quoted

**The trap.** A probability that changes by a factor of four between runs is not a measurement yet. Quoting one run, or the most favourable one, overstates what is known.

**Evidence.**
- TRICERATOPS results for TIC 38699429.01 on record: 0.17 and 0.19 raw (`cases/TTC-0007/paper/numbers.md`), 0.11 and 0.34 from the toolkit (`searches/TTS-0013/REPORT.md`; verdicts row `fpp.triceratops` 0.344, NFPP 0.26), and 0.075 after hand-removing the nearby-star scenarios.
- The README and `case.yaml` lead with "about 7%". The 34% run with NFPP 0.26 is not mentioned on the case page.
- `tools/transit/vetters.py` makes one `calc_probs` call per candidate. TRICERATOPS draws random samples, so repeated calls differ; published uses average many runs (typically 20 or more) and quote the spread.
- The 7.5% figure removes scenarios by hand and renormalises. That is legitimate only if the pixel test's own error rate is folded in, and the pixel test for this star was rewritten after first giving the wrong host (finding 2).
- The README's "under 1%" for a non-planet-sized object is, in its own words, "reasoned from the tests, not from a formal tool". It is a judgement written as a number.
- The calculator's starting odds assume a typical TESS target. Our survivors are not typical: they are what is left after NASA's pipelines have already taken the clear planets from the same stars. In the hourly runs about 650 signals that were not already known cleared the search cutoff, and none passed the cheap gates (ledger, "Done" entries). The honest starting odds for "a new signal we found is a planet" are much lower than the tool assumes.
- The calculator also assumes the dip is real. It says nothing about the chance the signal is noise or an instrument effect (findings 4 to 6).

**How much it matters.** High for the paper and the site, since this is the one number a referee will check first. It does not change the status: the candidate is "not validated" under every one of these values.

**Proposed fix.**
1. Change the toolkit to run TRICERATOPS at least 20 times per survivor and record the mean, spread, and every run (new `deep_tests` version; a testing-flow PR).
2. Report the range for TIC 38699429.01 (7.5% to 34%, with NFPP 0 to 0.26) everywhere a single value is now given, and find out why the toolkit's aperture and the paper's give different answers before submitting.
3. Replace "under 1%" with the plain statement it stands for: every non-planet scenario tested fails at least one test at 4.7 sigma or more.
4. Add a line to every FPP report: "assumes the dip is real and a typical target; our survivors are leftovers, so treat as optimistic".

### 4. A cutoff set at one extreme value, per-slice cutoffs, and copies in the null

**The trap.** "Above the highest upside-down score" sounds strict, but the highest of N noisy values is one of the least stable statistics there is. If the real sample contains as much noise as its null, the chance that at least one pure-noise signal beats the null's maximum is about one in two, for every sample, however large.

**Evidence.**
- `periodic_gates_v4.yaml`: the all-data cutoff 14.86 is one star (TIC 236936321). The per-season cutoff 12.0 is the vetting floor because nothing passed.
- Slice 3 of the G-dwarf run: one upside-down signal on TIC 141411009 moved that slice's cutoffs to 20.4 and 26.3, while the neighbouring slices of the same population kept 12.0 and 14.86 (ledger, PR #56). Stars of the same kind were judged against cutoffs differing by a factor of 1.8 depending on which hour they were searched.
- Hourly slices are 40 stars. A 40-star null that passes nothing shows only that the false-alarm rate is below about 7% per star.
- The rule in use is "frozen cutoff, raised to this sample's null where higher". It can only go up, slice by slice, and each slice's decision is made on very little data.

**The open question: should upside-down copies count toward the cutoff?** A copy (`dup_of`) is a signal that reuses the dips of a stronger signal on the same star. In the real run copies are set aside. In the null they currently count.

The answer follows from lesson 5 of the process guide ("make the null fair"): **the null must go through exactly the same steps as the real data.** If real copies are set aside, null copies must be set aside too. So the slice 3 copy should not have raised the cutoff.

Two cautions come with that answer:
- The rule is being decided after seeing its effect. Dropping null copies would let TIC 300013921 (0.959 d, 60 ppm, on the host of a known false-positive TOI) through the cheap gates. That signal must be treated as found by an after-the-fact rule: a lead that needs held-out sectors, not a detection.
- The copy in question was a 7 × spin-period echo that passed every other gate. That is a real way for the method to be fooled, and setting copies aside only hides it when the parent signal is also found. The n × spin gate now being built is the right cure, and it must be applied to both orientations.

**Proposed fix.**
1. Adopt the symmetric rule in writing: every selection step, including the copy rule, applies identically to real and upside-down runs. Add a test that feeds one light curve through both and checks the same rows are set aside.
2. Stop setting cutoffs per slice. Pool the nulls of all slices of one population and data source (the pooled toolkit null is already 1,703 stars) and fix one cutoff per population in a new `periodic_gates` version.
3. Set the cutoff from a fitted tail at a stated expected number of false alarms for the whole planned sample (for example 0.1), and record its uncertainty, instead of taking the maximum.
4. Get more than one null from each star: the upside-down copy plus two or three copies with the sectors shuffled in time. That triples the null at no download cost.

### 5. The upside-down null only imitates symmetric noise

**The trap.** Flipping a light curve shows what random scatter and symmetric wiggles can produce. It says nothing about effects that make dips but not bumps: scattered light and background over-subtraction, pointing jumps, an eclipsing neighbour, an asteroid crossing the background pixels. Clearing the flipped null means "not symmetric noise". It does not mean "real".

**Evidence.**
- The project has already met the reverse case twice: flipped flares set the comet cutoff at 52 instead of 28, and gave upside-down scores up to 984 on active stars. Asymmetry is common in this data, in both directions.
- Asteroids dominated the single-dip null (maximum 60 before the asteroid gate, 30.9 after). They only appear in the null because background subtraction turns them into both dips and bumps. Effects with no bump counterpart never enter the null.
- TIC 193980106: one dip with SES 39.7 against a null maximum of 30.93 from 12,820 stars, a margin of 28%. By the argument in finding 4, a margin that small is weak evidence on its own. Its case rests on the gates and the follow-up checks, not on the score.

**How much it matters.** Medium-high for single events, comets and white-dwarf dips, where there is no repetition to fall back on. Lower for periodic signals with many transits.

**Proposed fix.**
1. For single-event searches, add a second null that keeps dips as dips: search the light curves of other stars on the same camera and CCD at the same times (the common-mode gate does part of this), and search the target's background flux for a matching rise.
2. In case reports, word the detection claim as it is: "stronger than any symmetric-noise event in N stars", and list the dip-only effects each gate rules out.
3. For TIC 193980106, state the 28% margin on the case page next to the SES.

### 6. No project-wide count of tries, and held-out data is not an enforced gate

**The trap.** Each search sets its own cutoff for its own sample. Nothing adds up the chances across the project: about 43,500 real stars, roughly ten separate detection cutoffs (periodic M, K and toolkit; single dips in two length classes; white dwarfs twice; comets; crumbling planets; timing twice) and a new slice every hour. Each cutoff "above the null maximum" carries up to a one-in-two chance of a noise survivor. And the expensive tests (pixels, density, shape, TRICERATOPS) all assume the dip is real. Only one test checks whether a signal is real: seeing it again in data the search never used.

**Evidence.**
- Step 5 of the guide lists G7 (held-out sectors) as a gate, but there is no held-out step in `tools/transit` (no matches for it in the package), and only TIC 38699429 has a `holdout.new_sectors` row in the verdicts table.
- The single-dip cutoff was split into two length classes after the first run showed long dips were being lost. The calibration file says so honestly ("two classes double the look-elsewhere count").
- The search space keeps widening (all-data score over every period, ultra-short periods, QLP light curves), each with its own null, with no running total.

**How much it matters.** Medium now, because survivors are few and the strongest is far above any cutoff. It rises with every hourly run: at roughly one noise survivor per 1,000 stars after the cheap gates (two documented in about 1,700 null stars), 10,000 more stars means about ten.

**Proposed fix.**
1. Make the held-out check a real toolkit gate: when a star has enough sectors, search on a fixed subset and require the signal at the predicted time and depth in the rest. Where there is no spare data, record "unmeasured", which blocks an automatic pass.
2. Keep a tries ledger (one small file): stars searched, period range, number of cutoffs, per search. Every survivor's report then states the expected number of noise signals this strong across everything searched so far.
3. Treat any signal found after a rule change made with knowledge of that signal as a lead until new data confirms it.

### 7. Ruled-out signals are never revisited when a gate turns out too strict

**The trap.** A cutoff found too loose gets its old rows marked superseded. A cutoff found too strict does not. One failure removes a signal for good, and later searches skip stars already "settled". Survivors are re-tested again and again; the rejected never are. Purity is protected, but the "clean negative" results and completeness numbers are overstated.

**Evidence.**
- Of the ten supersede notes in the verdicts table, nine are for loose cutoffs, recording errors or blind searches. One is for an over-strict test (white-noise odd/even errors, 559 rows), and nothing records that those signals were vetted again.
- The single-event gate rejected every 3-transit signal "by arithmetic" until v5. The table holds 312 real signals whose final verdict is that gate (252 in the K-dwarf run); 44 of them had a largest-event share under 0.5, the range the v5 rule would now pass for three transits. None has been re-vetted.
- 68 K-dwarf signals were rejected by the flatness check, later shown to reject 43 of 49 strong short-period fakes on long light curves.
- The project's own measurement is that the established gate set rejects 55-57% of real TOI planets.

**Proposed fix.**
1. When a gate is replaced because it was too strict, mark the rows that failed only that gate with `vd.supersede()` and queue them for re-vetting under the new version.
2. Report every negative search as "nothing found, and the gates would have passed X% of planted planets", which the newer runs already do.

### 8. Planted fakes are easier and tidier than real planets

**Evidence** (`tools/transit/inject.py`, `tools/scorecard.py`):
- Fakes are flat-bottomed trapezoids with no limb darkening, all crossing the star's centre. Real transits include grazing ones, which are shorter and V-shaped and are exactly what the shape, duration and flatness gates penalise.
- The deep scorecard plants every fake with a 2-hour duration whatever the period or star, sizes 2-6 Earth radii and periods 1-30 days. The planets the project hopes to find are mostly smaller and longer.
- Fakes go into finished light curves. NASA's own cleaning step, which can weaken long or deep transits, is not tested.
- Fakes are planted on the null stars the gates were tuned on (finding 1).
- The project has already seen fakes mislead: the timing search (lesson 21), and the ultra-short-period run where planted dips probably set the "spin period" that then rejected them.

**Proposed fix.** Draw fakes from a physical model (limb-darkened, impact parameter uniform 0-1, duration from the star's density and the period, sizes and periods matching the target population), and report completeness only inside the range tested. Compare the measured properties of recovered fakes with recovered real TOIs (depth, duration ratio, flatness score); if the distributions differ, the fakes are not representative.

### 9. Small counts quoted without error ranges

Examples: "0 of 623 planets failed" (true rate could be up to 0.5%); "2 planets gained in 39" for the starspot change (no evidence of a gain: a coin-flip result); "36 → 41 of 60" (a net gain of five; whether that is more than chance depends on how many fakes flipped each way, which was not reported); "0 of 400 comets"; completeness tables to the nearest percent from samples of 12 to 60.

**Proposed fix.** Quote a 95% range beside every fraction (Wilson interval; "rule of three" for zero counts), and require a paired test before a PR claims an improvement.

### 10. What gets re-tested is chosen, not sampled

- TOIs for re-vetting are picked for "a checkable red flag" (process guide, step 8b). So "2 of 8 ruled out" says nothing about undecided TOIs in general, and should not be quoted as a rate.
- The adversarial pass re-tests only survivors. That is the right direction for purity, but each extra test is another chance to be over-strict (finding 7) and another place for after-the-fact repairs (finding 2).
- Two "weak leads" from run 1 (TIC 167088080, TIC 289623211) carry verdict `pass` under the superseded SDE 9 cutoff. A reader of the table sees them as survivors.

**Proposed fix.** Record the selection rule with each re-vet batch; add a verdict outcome for "lead, not tested to the current standard"; re-run the two leads through the current toolkit or mark them superseded.

### 11. Star timing cases: no known false-alarm rate

The rule "a wobble must be 5 times the largest of 12 fakes from the star's own light curve" is sensible but uncalibrated. Twelve fakes cannot show that noise beats the rule less than about 1 time in 13, and 280 binaries were searched. The strong cases (TIC 300560295 with a full gravity model, HD 34001 with Gaia support) do not depend on it. TIC 167304040, already downgraded to a lead, does. This area was not examined in depth for this audit.

**Proposed fix.** Run the 12-fake procedure on all 280 binaries and count how often the largest fake wobble on a quiet binary reaches one fifth of a claimed signal's size.

### 12. The held-out half of the answer key has been used

The vetting-test study did this properly: rules written first, cutoffs on one half, one scoring on the other. That holdout is now spent. Any new Gaia threshold tuned on the same TOIs (for example promoting a `gaia_flags_v1` flag to a kill test) would be tuned on data already seen.

**Proposed fix.** Use TOIs settled after 26 Nov 2026 as the next holdout (the study already lists this as a to-do), and note in `vetting_gates` which rows are spent.

### 13. Record-keeping gaps

- 112,967 of 466,330 verdict rows (24%) carry no model id, mostly from the backfill, so the comparison planned in `docs/MODELS.md` cannot cover them.
- Null verdict rows for the two documented upside-down passers are not findable under the toolkit's cutoff label, so the pooled null in finding 1 had to be cross-checked against the ledger by hand.

**Proposed fix.** Write a `verdict` row for every upside-down signal that passes all other gates, so the pooled false-alarm count is one query.

---

## What holds up well

- TIC 38699429.01's detection: SDE 127 and 130 in two separate searches, against a 0.1% survey false-alarm level of about 26.
- Frozen, versioned cutoffs with a registry, and tests that fail if a file is edited.
- "Unmeasured is never a pass", go-red tests and mutation canaries.
- The vetting-test study's written-first rules and one-shot holdout, including its honest list of rejected tests.
- Re-deriving the null on each new data source (QLP, ultra-short periods) instead of borrowing a cutoff.
- The pooled toolkit null: 0 of 1,173 vetted upside-down signals pass every gate.
- Completeness reported with every negative result in the newer runs.

## Suggested order of work

1. Finding 3 fixes 2-4 (wording and the FPP range for TIC 38699429.01): results-only, small, and needed before the paper goes out.
2. Finding 4 fix 1 (symmetric copy rule, written down) so the two gate threads now running build on it.
3. Finding 1 fixes 1-2 (false positives and pooled null in the scorecard): a testing-flow PR, and the one that protects everything after it.
4. Finding 6 fix 1 (held-out gate in the toolkit) and finding 7 fix 1 (re-vet the over-strict rejections).
5. The rest as the related code is next touched.

## Where the numbers come from

| Number | Source |
| --- | --- |
| 466,330 rows; 43,557 real stars; 112,967 rows without a model id | shared verdicts table, `vd.table()`, read 27 Nov 2026 |
| 1,703 null stars, 1,173 vetted upside-down signals, 0 passing all gates; 1,218 real stars | same table, rows with `threshold_version` containing `periodic_gates_v4` or `v5`, superseded rows dropped, `data_kind` inverted / real |
| 312 single-event verdicts, 252 in the K-dwarf run, 44 with share under 0.5; 68 flatness rejections | same table, real `verdict` rows, share parsed from `reason` |
| TRICERATOPS 0.17, 0.19, 0.075 | `cases/TTC-0007/paper/numbers.md` line 31 |
| TRICERATOPS 0.344 (NFPP 0.26), 0.11 | verdicts row `fpp.triceratops`, sample `toolkit-validation-2026-11-26`; `searches/TTS-0013/REPORT.md` |
| SDE 127.3, 130.3 | verdicts rows `search.sde` for TIC 38699429 |
| SES 39.7 vs 30.93 | verdicts `verdict` row for TIC 193980106; `calibration/single_transit_gates_v2.yaml` |
| Scorecard counts | `tests/scorecard_baseline.json` |
| Slice 3 cutoffs 20.4 / 26.3 | `/mnt/project-files/hourly-searches/LEDGER.md`, findings entry of 27 Nov 2026 |
| 95% ranges | Wilson interval; zero counts by the rule of three (3/N) |

Audit by `claude-fable-5-2`. No light curves were re-analysed; every number above is a count from recorded results.
