# Going back over old decisions (audit follow-up, 27-28 Nov 2026)

**In plain words:** the method audit ([docs/METHOD_AUDIT.md](../../docs/METHOD_AUDIT.md)) pointed out two kinds of old
decision that nobody had gone back to. First, signals that were thrown out by a check we later found was too strict
(finding 7). Second, two weak leads from the very first planet run that were set aside and never tested again,
while the stars we liked got test after test (finding 10). This folder goes back to both, and both are now done. **Result of the second part (28 Nov, evening): of 330 signals
thrown out by the two over-strict checks, none passes today's checks.** Sections 3 and 4 add two small measurements
for findings 11 and 5, and section 5 scores the held-out check (finding 6).

## 1. The two leads from planet run 1 (`scripts/leads_deep.py`)

TIC 167088080 (dips every 0.97995 days) and TIC 289623211 (every 2.30312 days) were written down as leads on
25 Nov and not looked at again. On 27 Nov both were put through today's search and cheap checks
(`periodic_gates_v6`): both signals are found again and both pass. They then went to the deep tests
(`deep_tests_v6`).

| Star | Cheap checks | Deep tests | Where it stands |
| --- | --- | --- | --- |
| TIC 167088080 | pass (all-data score 27.0, cutoff 14.86) | **fails LEO-Vetter**, the independent vetting package, which flags it as a false alarm: a signal that does not look like a real repeating dip | Unconfirmed signal, with a failed test. Not a candidate |
| TIC 289623211 | pass (all-data score 38.4; the per-season score, 10.2, is below its cutoff of 12.0) | passes every test that could be measured: the pixels put the dip on the target, LEO-Vetter raises no flag, the density fits, the held-out check sees it again at the same depth (S/N 7.5). The shape test is not measured (dip too shallow). **False-positive probability 9.5%** (mean of 20 runs, range 8.9 to 10.0%; nearby-star part 0.04%), against the 1.5% a strong candidate needs | Unconfirmed signal. Not ruled out, and not strong |

More on TIC 167088080, from `data/leads_deep.json`: the dip is 0.08% deep and too weak to be located in the
pixels, so which star dims is not measured; the shape test is not measured either. The new held-out check sees the
signal again in data that had no say in its timing (S/N 5.2 in the weaker direction), but at half the depth of the
other half of the data, the edge of what that check accepts. A dip whose depth halves between two halves of the
data fits LEO-Vetter's verdict. Neither star gets a case page from this run: one failed a test, the other is not strong. (Later on 28 Nov Derek chose to give TIC 289623211 a case page as an unconfirmed signal: `cases/TTC-0025/`.)

More on TIC 289623211: 341 dips of 0.05% every 2.30312 days, seen over 37 sectors. All seven neighbours bright
enough to cause the dip are excluded by the pixels, and the chance that the dip belongs to a known nearby star is
0.04%. The false-positive probability of 9.5% is the calculation's estimate that something other than a planet on
this star makes the dip. Nearly all of it is one case: a planet circling an unseen companion star bound to the
target (about 9%). The breakdown gives 79% to a planet on the target and 12% to a planet on the target that also
has an unseen companion, which still counts as a planet. It
assumes the dip is real and a typical target. Two cautions specific to this star: the per-season search score is
below its cutoff, so the detection rests on the all-data score alone; and a dip this shallow on a star watched this
long is where a faint leftover instrument pattern could hide, which the false-positive calculation does not test.
The held-out check speaks against that (both halves of the data show the same depth), but it is a new check that
has not been scored yet. So it stays an unconfirmed signal, and whether it gets a case page is Derek's call.

The first run of this star's false-positive calculation (3.4 hours) was lost when a working file was deleted while
it ran. That pass is marked superseded in the verdicts table (`2026-11-28_run1-leads-deep-2026-11-27_024009`);
the result above is from the repeat (`..._951cb8`).

A first pass on a fresh cloud machine lacked the LEO-Vetter and TRICERATOPS packages, so those two tests came
back "not measured" for want of software. That run is marked superseded in the verdicts table
(`2026-11-28_run1-leads-deep-2026-11-27_3a67b4`); the numbers above are from the repeat with both installed
(`..._6864ca`).

## 2. Signals thrown out by checks that were later loosened (`scripts/revet_overstrict.py`)

Two checks were found too strict and have since been replaced: the "no single dip carries too much of the signal" check
(its old cutoff rejected every signal with exactly three dips, by arithmetic) and the flatness check (measured
without bridging over the dips). The signals they had already rejected were never looked at again.

`scripts/revet_overstrict.py list` pulls them from the shared verdicts table: **330 signals on 116 stars** whose
final verdict was one of those two checks under the old gate versions (`data/overstrict_signals.csv`):

| Search sample | Single-dip check | Flatness check |
| --- | --- | --- |
| K dwarfs (planet run 3) | 252 | 68 |
| Sun-like stars, southern zone | 5 | 0 |
| Faint red dwarfs, northern zone | 3 | 0 |
| Nearest 500 orange and red dwarfs | 2 | 0 |

`scripts/revet_overstrict.py run` searches each of the 116 stars again and judges every signal with today's
gates (`periodic_gates_v6`). It ran on the evening of 28 Nov (Pacific), once NASA's archive answered again. All 116
stars were measured (7 to 43 TESS sectors each); none came back "not measured".

| | Signals | Found again today | Pass today's checks |
| --- | --- | --- | --- |
| Rejected by the old single-dip check | 262 | 35 | 0 |
| Rejected by the old flatness check | 68 | 12 | 0 |
| **All** | **330** | **47** (on 23 stars) | **0** |

Source: `data/revet.jsonl.gz` (every signal judged today, per star) and `data/revet_summary.json`.

- **Found again** means today's search lists a signal on that star at the old period, or at a simple multiple of it
  (ratios up to 3). The other 283 are not among today's signals for their star at all.
- Of the 47 found again, nearly all stop at the very first check: their search score is below the cutoff set from
  upside-down light curves. In other words they were too weak to count, whatever the two old checks said. A
  few fail a later check instead (two are detections NASA already lists, two fail today's flatness check, one
  fails today's single-dip check).
- No star in the list has any passing signal at any period.

So the two over-strict checks did not cost the project a candidate in these samples. No old row in the verdicts
table was marked superseded, because the rule is to do that only for signals that now pass, and none does. Today's
results are recorded as their own run (`2026-11-29_audit-revet-overstrict-2026-11-28_9b15b0`: one row per star and
one verdict row for each of the 1,002 signals judged).

An earlier attempt on the night of 27-28 Nov counted nothing: NASA's archive (archive.stsci.edu) refused
connections, so every star came back "not measured".

## 3. How often does noise beat the star-timing rule? (finding 11, `scripts/timing_false_alarm.py`)

The star-timing searches accept a timing wobble only if it is at least 5 times the largest wobble measured on 12
fakes: copies of the star's own eclipse placed in quiet parts of its own light curve at a perfectly steady period.
The audit pointed out that nobody had measured how often noise alone beats that rule.

The round-2 timing search ([TTS-0060](../TTS-0060/)) kept its fakes: 507 of them on 43 shortlisted stars
(`searches/TTS-0060/data/ceiling12.csv`). Each fake is pure noise by construction. So each one was taken in turn
as if it were the real signal and compared with the largest of the same star's other fakes.

| A fake must beat the star's other fakes by | False alarms | Rate (95% range) |
| --- | --- | --- |
| 5 times (the rule) | 0 of 507 | under 0.6% (0 to 0.75%) |
| 4 times | 0 of 507 | under 0.6% |
| 3 times | 0 of 507 | under 0.6% |
| 2 times | 4 of 507, on 4 stars | 0.8% (0.3 to 2.0%) |

Source: `data/timing_false_alarm.json`.

- **In plain words:** on these stars, noise never came within a factor of 3 of beating the rule. The factor 5 has
  room to spare. With 43 shortlisted stars, the expected number of noise-only passes is under 0.3.
- **Why the rule uses the star's own fakes:** noise differs enormously from star to star. Across 270 stars with one
  fake each (`searches/TTS-0060/data/null_sample_all.csv`), the fake wobble has a median of 1.6 minutes, but one
  star in twenty exceeds 89 minutes. More than a third of those stars (105 of 270) show a fake wobble larger than a
  fifth of the wobble claimed for TIC 237290473 ("Waltz"). A single cutoff for the whole sample would be useless;
  each claimed star beats its own fakes by 22, 34 and 68 times.
- **Limits.** These are round 2's stars, not the 280 of round 1, whose fakes were not kept. The 43 are shortlisted
  stars, not a random draw. The fakes of one star share its light curve, so they are not fully independent. Each
  fake was judged against 11 others, not 12, which can only raise the count.

## 4. Do one-off dips outnumber one-off bumps? (finding 5, `scripts/single_dip_asymmetry.py`)

The upside-down null only imitates noise that makes dips and bumps alike. An effect that makes dips and never
bumps would not show up in it. If such effects often got through the gates, the single-dip search would keep
clearly more dips than its upside-down twin keeps bumps. Counted from the search of 12,820 stars
(`cases/TTC-0012/data/triage_A1.csv`, events that pass every gate):

| Score at least | Stars with a dip | Stars with a bump |
| --- | --- | --- |
| 12 | 6 | 4 |
| 15 | 3 | 2 |
| 20 | 3 | 2 |
| 25 | 3 | 2 |

Source: `data/single_dip_asymmetry.json`.

- Of the 3 dip stars above score 15, two are eclipsing binaries (real dips) and the third is TIC 193980106 ("Solo").
  Leaving out the real eclipses, dips do not outnumber bumps.
- **What this shows:** no sign of a large population of dip-only false alarms getting through the gates.
- **What it does not show:** the counts are tiny. A dip-only effect that fools the gates on a few stars in 12,820
  would not be visible here, and one such event is all it takes to imitate Solo. This is a count from an existing
  run, not the "dips stay dips" null the audit proposed (searching other stars on the same camera at the same
  time, and the target's own background). The search's common-mode and background gates cover part of that for
  each event; a full second null is still to be built, and it would be a change to the testing flow.

**Shared dips (added 29 Nov).** A camera-wide artefact would make dips on several stars at once. So for every event
before any gate (score above 7; `cases/TTC-0012/data/events.jsonl.gz`) we asked: does another star on the same
sector and camera show an event of the same direction within 0.2 days? The share is compared with what the
camera's own event rate gives by chance.

| Score at least | Dips with a partner (above chance) | Bumps with a partner (above chance) |
| --- | --- | --- |
| 7 | 73.5% of 20,964 (+8.7 points) | 71.3% of 18,811 (+10.2 points) |
| 12 | 66.3% of 8,765 (+1.9) | 65.3% of 7,768 (+4.2) |
| 20 | 61.8% of 4,344 (-1.8) | 61.3% of 3,645 (+0.2) |

Dips do not coincide across stars more than bumps do. Shared effects exist at low scores, in both directions
alike, which the upside-down null does represent. The "by chance" figure is a rough one (a steady event rate over
the sector), so only the comparison between the two columns is meaningful.

**Design for the second null (not built).** On 29 Nov Derek froze toolkit changes until the DIPLO switch, so this is
written down for later and nothing in the testing flow was changed:
1. For each star searched, also search a control light curve made from the pixels just outside its aperture
   (same sector, same times). A planet cannot dim empty sky; scattered light, pointing jumps and a neighbour's
   eclipse can. Control events are dips that stayed dips.
2. Apply every gate to the control events exactly as to the real ones (AGENTS.md: real and null treated alike).
3. The cutoff becomes the larger of the upside-down maximum and the control maximum, per duration class.
4. Cost: it needs image cut-outs for every star, not only light curves. On 12,820 stars that is a long run.

## 5. Scoring the held-out check (finding 6, `scripts/holdout_score.py`)

The held-out check (`holdout.split_half`) fixes a signal's timing from half of its dips and looks for the dip in
the other half. Since v1.1 it has been shown on case pages and has not been allowed to change a verdict. Before it
may, it had to be scored. This scores it with its settings unchanged (`deep_tests_v6`), on the development half
of the settled-TOI answer key ([TTS-0055](../TTS-0055/)), 135 stars. The locked half was not read.

- **Real signals:** the 135 settled TOIs at their known periods (75 planets, 60 false positives). Both kinds are
  real dips: a false positive on that list is nearly always a real eclipse on the wrong star or of the wrong
  kind, which this check is not meant to catch.
- **Noise:** the same 135 light curves turned upside down and searched as usual. The three strongest signals of
  each are noise by construction.

| | Tried | Seen again (pass) | Called missing (fail) | Not decisive |
| --- | --- | --- | --- | --- |
| Known planets | 75 | 48 (64%, 53-74%) | 11 (15%, 8-24%) | 16 |
| Known false positives (real dips) | 60 | 36 (60%, 47-71%) | 9 (15%, 8-26%) | 15 |
| All real signals | 135 | 84 (62%, 54-70%) | 20 (15%, 10-22%) | 31 |
| Noise, strongest signal per star | 135 | 1 (0.7%, 0.1-4%) | 11 | 123 |
| Noise, three strongest per star | 405 | 2 (0.5%, 0.1-1.8%) | 43 | 360 |

Source: `data/holdout_score.json` (counts and 95% ranges), `data/holdout_score.jsonl.gz` (every star).

**What this says.**
- **A pass can be trusted.** Noise passes about 1 time in 200, real signals 6 times in 10.
- **A fail cannot.** The check calls 15% of real, settled signals "missing", including 11 known planets, some of
  them very strong (TOI-442.01 was expected at 48 times the noise and "measured" at nothing).
- **Why it fails on real planets (checked on four of the 20).** In each, one half of the data is a single sector.
  The period fitted from that half alone is off by a tiny amount (for TOI-442.01, 0.0015 days in 4.05). Carried
  across the two-year gap to the other half, that puts the predicted dips 0.2 to 0.7 days from where they are,
  several times the dip's length. The check then looks at empty light curve and reports the dip missing. In the
  other direction, where the fitted half is long, all four are seen at full strength. The other 16 were not
  examined one by one.
- **Not decisive is common** (23% of real signals, 89% of noise), so requiring a pass would hold back about 4 real
  signals in 10.

**Recommendation.** Leave the check as it is today: shown, and unable to change a verdict. As scored, letting it
rule signals out would wrongly remove about 1 real planet in 7. The repair is small and known: when the period
from the fitted half is not precise enough to reach the other half (its uncertainty times the gap is a good
part of the dip's length), call that direction "not measured", never "missing". It belongs in DIPLO after
the switch, followed by this same scoring, and then the decision is Derek's. Until then a pass on a case page
(as on TTC-0025) is real supporting evidence, and a fail should be read as "look again", not "ruled out".

## What this does not show

- Two leads is not a sample. The audit's point stands: follow-up effort went to favoured stars. A fair measure
  needs a random draw of rejected signals. Part 2 is not a random draw either, but it is complete: every signal
  the two over-strict checks rejected in those samples.
- A signal that comes back after a check was loosened passes a rule decided after it was first seen, so it starts
  again as an unconfirmed signal (AGENTS.md, "motivated by" rule).
