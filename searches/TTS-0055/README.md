# Giving the scorecard a "false positives" side (27 Nov 2026)

**In plain words:** the scorecard is the set of numbers every change to the search is scored against; none of them may
get worse. The method audit ([docs/METHOD_AUDIT.md](../../docs/METHOD_AUDIT.md), finding 1) found it leaned one way.
It counted real planets kept in five different ways, but the only "noise let through" number that ran on every
change was computed on the same 100 stars the cutoff was set on, so it was zero by construction, and the only real
false positives in it were five stars scored by two Gaia tests. A change that passes more of everything would have
looked like pure improvement. This folder adds the missing side.

No gate or cutoff is changed here. These are new scorecard lines, and their first values.

## 1. An answer key of settled small candidates (`scripts/answer_key_small.py`)

Rules written down in the script before anything was scored: NASA TOIs that follow-up teams have settled as a
confirmed or known planet (CP, KP) or as a false positive (FP), listed size under 8 Earth radii, period 0.5 to 30
days, one TOI per star, 150 of each drawn at random (seed 2027) from stars with a TESS-SPOC light curve (9 drawn
stars had none and were skipped). The 24 TOIs of the scorecard's existing known-TOI line are left out. TOI list
fetched 2026-11-27T03:08Z. Each signal is measured once at its TOI period with the shared toolkit and stored, with
the star's radius and mass, in `data/answer_key_small.jsonl.gz`. The scorecard replays the stored measurements
through the current cheap gates in a few seconds.

Half the stars (chosen by a hash of the TIC number, so it cannot depend on how a star turned out) are the
**development half** and count toward the baseline. The other half is **locked**: `scorecard.py --locked` prints
it, and it is for confirming a change that was developed on the first half, never for choosing between versions.

Development half, gates `periodic_gates_v6` (source: `numbers.json`, written by `scripts/make_numbers.py`):

| | Count | 95% range |
| --- | --- | --- |
| Known small planets kept | **52 of 87** (60%) | 49 to 69% |
| Settled false positives caught | **38 of 69** (55%) | 43 to 66% |

- **Lost planets, first gate that did not pass (35):** light changing between dips (G1_oot) 9; odd and even dips
  differ 3; one dip dominates 3; a season too weak 3; second eclipse 2; too weak overall 1; two not measurable; and
  12 whose measurement left the TOI period (see below).
- **False positives not caught (31):** 9 whose measurement left the TOI period, and 22 that no cheap gate fails.
  Going by NASA's own notes, most of those 22 are dips that really belong to a neighbouring star (notes such as
  "retired as NEB", "centroid offset"). The cheap gates look only at the light curve and cannot see that; the pixel
  test, which comes after them, is the one built for it. So "55% caught" is the cheap gates alone, not the whole
  chain.

**One rule was added after the first look, and it lowers a score.** For 43 of the 300 rows (21 in the development
half) the toolkit's fit did not stay at the TOI period: it moved to a multiple of it or to another signal on the
same star. The first scoring counted those rows like any other, which gave 47 of 69 false positives caught: nine
false positives were being "caught" for failing a gate at a period that was not theirs. Those rows now count as
not measured, so neither kept nor caught. The planet count did not change (none of the 12 had passed). Both values
are given here because the rule came after seeing the numbers.

**The locked half has been read once**, at this first scoring, before the rule above was added: 36 of 63 planets
kept, 56 of 81 false positives caught. No gate has been changed in response to it.

## 2. Upside-down signals from six searches, replayed (`pooled_null_false_alarms`)

Flipping a light curve upside down turns dips into bumps, so nothing in it can be a transit; whatever passes is
noise the checks let through. The scorecard's old fast line used the 100 stars the cutoff was set on. The new line
replays the stored upside-down signals of six searches the cutoff was not set on (906 stars searched upside down;
575 vetted signals after copies are set aside the same way as in a real run) through the current gates on every
pull request.

Result under `periodic_gates_v6`: **0 of 575 pass** (95% range: under 0.6% of signals). None passes even with the
search-score gate switched off: on these stars the other cheap gates stop every upside-down signal by themselves.
The three upside-down signals that do pass every gate but the score (scores 14.86, 14.47 and 12.75, against a
cutoff of 14.86) are all in the 500-star calibration run, which the existing `null_false_alarms` and deep lines
replay. Between them the two lines now go red if a change lowers the score cutoff or lets through noise that a
quality gate used to stop.

## 3. Fake planets with realistic shapes (deep tier)

The planted fakes used so far are boxes: flat-bottomed, all central crossings, drawn evenly in depth. Real small
planets have sloped edges, often cross near the star's edge (shorter, V-shaped dips), and are mostly small. The deep
tier now also plants 40 fakes drawn the realistic way (`inject.physical_draw`, `inject.transit`: radius 1 to 4
Earth radii, period 1 to 50 days, crossing point anywhere up to the star's edge, limb-darkened shape) in stars the
other lines do not use. Its values are in the pull request's scorecard table.

## What this does not fix

- The answer key holds TOIs, which NASA's pipeline found first; it is biased toward clean signals, as the existing
  known-TOI line is.
- 87 and 69 are small numbers: a real change of less than about ten percentage points cannot be told from chance
  on this key.
- The upside-down replay only covers noise that looks the same either way up (audit finding 5).
