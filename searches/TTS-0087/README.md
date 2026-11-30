# TTS-0087: planets around young stars in the Pleiades, Sco-Cen and Taurus, slice 2 (clean negative)

**In plain words:** we searched 493 young stars (about 5 to 125 million years old, against 4,600 million for the
Sun) in the Pleiades cluster, the three parts of the Scorpius-Centaurus group and the Taurus star-forming region, for
planets crossing in front of them on orbits from half a day to 400 days. This is the first young-star search run with
the new cleaning for spotted stars (merged 29 Nov 2026, PR #250), which on the deep scorecard finds 11 of 16 known young
planets instead of 3. **No new candidate survived.** 254 new signals stood out from the noise and every one failed a
cheap check, mostly the stars' own spots, pulsations and flicker. Fake planets planted in the same light curves show what
the search can and cannot see here: it keeps about half of the Neptune-to-Jupiter-sized planets on orbits under 3 days and fewer on
longer orbits, but almost no planets smaller than Neptune, so "nothing found" says little about small planets around these stars.

Run 30 November 2026 by Claude (model `claude-opus-5-5`) for Derek, in the thread "Hunt planets around young stars"
(ledger Queue line "Planets in young groups slice 2"). Verdict rows: sample `young-moving-groups-s2` in the shared
verdicts table (run ids in `provenance.json`). Slice 1, on 17 other young groups with the old cleaning: [TTS-0077](../TTS-0077/).

## What was searched

| | |
|---|---|
| Star list | The "bona fide" members of young associations in Gagné et al. 2018 (BANYAN Σ, ApJ 856, 23; the same 1,406-row table as TTS-0077, `../TTS-0077/data/banyan_members_gagne2018.csv`) |
| Groups (slice 2) | Pleiades (187 members), Taurus (123), ρ Oph (182), Upper Centaurus-Lupus (102), Upper Scorpius (85), Lower Centaurus-Crux (82): 761 members |
| TESS ids | Matched to TIC v8.2 by 2MASS id in a 10" cone (740), else nearest within 3" (15); 6 no match (`scripts/ticmatch.py`, `data/tic_match.csv`). After dropping T mag > 16 (71): **684 stars** (`data/list_all.csv`) |
| Already searched | None of the 684 went through this periodic search before (83 were in the exocomet or single-dip searches, which are different methods) |
| With a light curve | **493** have TESS-SPOC full-frame light curves (median 5 sectors, up to 8; `data/light_curves.csv`): Pleiades 186, Taurus 116, UCL 98, LCC 81, Upper Sco 12. **191 have none** (`data/no_lightcurve.csv`): all 105 ρ Oph stars left after the brightness cut and 73 of 85 Upper Sco stars (faint, crowded, dust-dimmed), recorded as `unmeasured`, not as clear |
| Kinds of star | 79 red (M) dwarfs, 143 orange (K), 64 Sun-like (G), 52 F, 94 hotter (A/B), 61 with no TIC temperature; T mag 2.0-16.0 (median 9.8); 80-190 pc (median 131 pc) |
| Periods | 0.5-100 days on the per-season score, 0.5-400 days (or half the data span) on the all-data score: the toolkit default |
| Method | shared toolkit `tools/transit` at main `ade7450` (tools unchanged at `385b655`), gates `calibration/periodic_gates_v7.yaml`, with the automatic notch cleaning for strongly variable stars (`periodic.prep`): it was chosen for 123 of 493 stars in the real run and 120 in the upside-down run (the choice is made on each light curve as given, so flipped light can tip a borderline star either way). Every peak scoring above 12 was vetted, real and upside-down alike (`scripts/triage.py`, `scripts/analyse.py`, from TTS-0077 with v7) |
| Known-object lists | TOI list fetched 2026-11-29T05:59:14Z, plus CTOIs, SPOC TCEs, NASA confirmed planets and T16 (toolkit default), at period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/injections*.json`)

1. **Noise baseline (upside-down null, same 493 stars, same code):** 1,104 upside-down peaks vetted; **4 passed every
   gate except the score** (TIC 440701653 at 0.82 d, score 15.41; TIC 61139371 0.56 d, 13.59; TIC 35159593 4.20 d,
   12.80; TIC 67787715 0.77 d, 12.49; three are hot, pulsating Pleiades A stars or a young K dwarf). All four passed the
   flatness check the ordinary way (χ² under 3), not through the new v7 route. So this sample's per-season cutoff rises
   from the frozen 12.0 to **15.41**; the all-data cutoff stays 14.86. Recorded as upside-down survivors in the verdicts table.
2. **Above the cutoff:** 299 separate signals on 149 stars. 45 match a NASA pipeline detection (SPOC TCE) on the same
   star. **254 are new (on 132 stars), and 0 passed every cheap gate.** First check failed: light wavy between dips
   (spots, flicker, pulsation) 91, odd/even dips differ 69, second eclipse 57, too weak once measured 33, no dip once
   measured 3, one event carries the signal 1. Most failures are at periods under 20 days (166); the long-period ones
   (100-380 d, 49) are almost all odd/even (41), the usual sign of a few unrelated dips lined up.
3. **Even below the cutoff,** no new real signal passed the other gates: the only real signal in the whole sample that
   passes every quality gate is a known one (a NASA TCE at 0.8138 d, 776 ppm, on TIC 382619547, a young K4 star in
   Lower Centaurus-Crux; no TOI on it). Here the upside-down light curves gave more gate-passing signals (4) than the
   real ones gave new ones (0).
4. **Known planets:** no TOI with a period is in this sample (none of the 16 known young planets on the scorecard is a
   BANYAN 2018 bona fide member of these groups), so this run has no known-planet check of its own; the scorecard's
   `deep_young_*` lines cover it.
5. **Fake planets (planted in the same light curves, `inject.physical_draw`, 0.5-50 days; "found" = above this sample's
   cutoff):**

| Fakes | Planted | Found above the cutoff | Passed the gates |
|---|---|---|---|
| 0.7-4 Earth radii | 60 | 8 (13%, 95% range 7-24%) | 0 (under 5%, i.e. under 3 of 60) |
| of those, 2-4 Earth radii | 21 | 7 (17-55%) | 0 |
| of those, under 2 Earth radii | 39 | 1 (0.5-13%) | 0 |
| 4-10 Earth radii (Neptune to Jupiter size) | 40 | 15 (38%, 24-53%) | 9 (23%, 12-38%) |
| of those, orbits 0.5-3 d | 12 | 8 (39-86%) | 6 (25-75%) |
| orbits 3-10 d | 7 | 3 (16-75%) | 1 (3-51%) |
| orbits 10-50 d | 21 | 4 (8-40%) | 2 (3-29%) |

   Of the 15 big fakes found, 5 were planted on stars that got the new notch cleaning, and all 5 passed every gate. Of the
   6 big fakes stopped, 4 failed the size gate (G3, measured radius over 8 Earth radii; two of them also the duration
   gate): three were planted at 8.7-9.7 Earth radii, so that is the gate working as designed, and one at 6.0. The other
   two (orbits of 14.7 and 15.1 days) failed the flatness check among others. Of the 8 small fakes found, 7 failed the
   flatness check (light wavy between dips), all on stars cleaned the ordinary way; 5 also measured too large (G3) and
   too long (G4).
   With the frozen cutoff of 12.0 instead of this sample's 15.41, one more small fake would have counted as found (it
   failed odd/even), so the raised cutoff cost almost nothing here.
   For comparison, slice 1 (TTS-0077, old cleaning, v6 gates, different stars) found 13 of 40 big fakes and passed 4
   (4-23%), and passed 4 of 60 small ones (3-16%). The ranges overlap, so these two runs alone do not show a change
   either way; the deep scorecard is the measured comparison.

## What this means

- No new planet candidate around these young stars.
- The search can see Neptune-sized and larger planets on short orbits (a few days) around these stars reasonably well,
  including on the most strongly spotted ones now that they get the notch cleaning. It is still close to blind to planets
  smaller than Neptune here: 0 of 60 small fakes passed. These stars are farther away (median 131 pc) and fainter
  (median T mag 9.8) than slice 1's, which makes small dips harder in any case.
- ρ Oph and most of Upper Sco could not be searched at all: they have no TESS-SPOC light curves. A search there would
  need light curves made from the TESS images directly (TESScut), which this toolkit does not do for periodic searches.

## Suggested test improvements

1. **Flatness check (G1_oot) on small fakes around young stars** (likely). 7 of the 8 small (0.7-4 Earth radii) fakes
   found failed it (4 of them as the first failed gate), all on stars cleaned with the running median, not the notch (`data/injections.json`, `first_fail` and
   `detail`). Evidence is 7 of 8 (95% range 53-98%), and the ledger's findings list already has the G1_oot weakness, so this
   adds numbers to that line rather than a new item. Cost side: in this run's upside-down light curves the flatness check
   is what stopped many signals, and all 4 upside-down survivors passed it already, so loosening it further would very
   likely let more upside-down signals through; not measured here.
2. **Size and duration gates on small fakes** (hunch). Of the 8 small fakes found, 5 measured over 8 Earth radii (G3) and
   5 too long (G4) although they were planted at 2.0-3.9 Earth radii. That points at the fit of shallow dips on these stars
   (or the TIC radius of pre-main-sequence stars) rather than at the gates; 8 fakes are too few to say which.

Otherwise none.

## Files

- `scripts/`: `ticmatch.py` (star list to TIC; run with `PLE,UCL,USCO,LCC,TAU,ROPH`), `fetch.py` (light curves; run in 4
  parts, `FOUT`/`FTHR`), `srch.py`, `triage.py`, `analyse.py` (cutoffs, gates, verdict rows), `toi_recovery.py` (no TOI in
  this sample), `inject_run.py` (`RP_RE=4,10 INJ_TAG=big` for the big fakes), `record_inject.py` (reads this sample's
  cutoff from `numbers.json`), `mastpatch.py` (MAST download route; does not touch the shared-cache size cap). Run from a
  work folder holding `members.csv` (the TTS-0077 table), `list_all.csv` and `list_search.csv` (= `data/sample.csv`).
- `data/`: star lists, `light_curves.csv`, `no_lightcurve.csv`, `numbers.json`, `injections.json` (0.7-4 Re),
  `injections_4-10Re.json`, raw search, triage and injection output (`*.jsonl.gz`).
- Light curves themselves stay in the shared cache (`lccache`); `scripts/fetch.py` re-downloads them.
