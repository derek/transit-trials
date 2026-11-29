# TTS-0077: planets around young stars in nearby moving groups, slice 1 (clean negative, low sensitivity)

**In plain words:** we searched 294 young stars (about 5 to 150 million years old, against 4,600 million for the
Sun) that belong to 17 nearby "moving groups" and young clusters, for planets crossing in front of them on orbits
from half a day to 400 days. Young planets are rare finds and tell us how planets shrink and lose their air as they
age. **No new candidate survived.** 172 new signals stood out from the noise, and every one failed a cheap check
(mostly the star's own spots and flickering, which young stars have a lot of). **The search is weak on these
stars**, though: it missed both known young planets in the sample (DS Tuc A b and HIP 94235 b), and it found only
13 of 40 fake Neptune-to-Jupiter-sized planets planted in the same light curves. So "nothing found" here says
little about whether these stars have planets; a search tuned for spotty young stars would be needed first.

Run 29 November 2026 by Claude (model `claude-opus-5-5`) for Derek, in the thread "Run second queued discovery
hunt" (ledger Queue line "Planets in young nearby moving groups (stars < 200 Myr), with rotation removed").
Verdict rows: sample `young-moving-groups-s1` in the shared verdicts table (run ids in `provenance.json`).

## What was searched

| | |
|---|---|
| Star list | The "bona fide" members of young associations in Gagné et al. 2018 (BANYAN Σ, ApJ 856, 23; VizieR J/ApJ/856/23/members, 1,406 rows, `data/banyan_members_gagne2018.csv`) |
| Groups kept (slice 1) | The 17 nearby moving groups and young clusters younger than 200 Myr: β Pic (41 searched), Tuc-Hor (38), AB Dor (33), TW Hya (23), 32 Ori (21), ε Cha (20), Columba (19), IC 2391 (14), η Cha (13), Platais 8 (11), χ¹ For (11), Corona Australis (10), 118 Tau (10), Octans (9), IC 2602 (9), Upper CrA (7), Carina (5). Left out: Hyades, Coma Ber, Ursa Major and Carina-Near (older than ~200 Myr); Pleiades, Sco-Cen (UCL, LCC, US), Taurus and ρ Oph are queued as slice 2 |
| TESS ids | Matched to TIC v8.2 by 2MASS id in a 10" cone (355), else nearest within 3" (43); 12 no match (`scripts/ticmatch.py`, `data/tic_match.csv`). After removing duplicates (binaries listed twice) and T mag > 16: 362 stars |
| Already searched | 15 of them (AU Mic among them) were searched with the same method in TTS-0070 (the 20 pc census) and were skipped (`data/skipped_already_searched.csv`) |
| With a light curve | **294** have TESS-SPOC full-frame light curves (median 3 sectors, up to 33; `data/light_curves.csv`). 53 have none (`data/no_lightcurve.csv`): recorded as `unmeasured`, not as clear |
| Kinds of star | 71 red (M) dwarfs, 57 orange (K), 47 Sun-like (G), 46 F, 47 hotter (A/B), 26 with no TIC temperature; T mag 2.4-15.8 (median 9.0); 21-186 pc (median 65 pc) |
| Periods | 0.5-100 days on the per-season score, 0.5-400 days (or half the data span) on the all-data score: the toolkit default. The toolkit removes spot patterns faster than 3 days (`remove_rotation`), which is the "rotation removed" step the ledger asked for; nothing was changed for young stars |
| Method | shared toolkit `tools/transit` at main `7962028`, gates `calibration/periodic_gates_v6.yaml`. Every peak scoring above the frozen per-season cutoff (12.0) was vetted, real and upside-down alike (`scripts/triage.py`, `scripts/analyse.py`, copied from TTS-0070) |
| Known-object lists | TOI list fetched 2026-11-29T05:59:14Z, plus CTOIs, SPOC TCEs, NASA confirmed planets and T16 (toolkit default), at period ratios n/m up to 10 |

## What happened (numbers from `data/numbers.json`, `data/toi_recovery.csv`, `data/injections*.json`)

1. **Noise baseline (upside-down null, same 294 stars, same code):** 719 upside-down peaks vetted; **none** passed
   every gate except the score, so the cutoffs stay at the frozen values (12.0 per season, 14.86 all data).
2. **Above the cutoff:** 220 separate signals on 126 stars. 48 match a NASA pipeline detection (SPOC TCE) on the
   same star. **172 are new (on 101 stars), and 0 passed every cheap gate.** First check failed: odd/even dips differ
   70, light wavy between dips (spots, flicker) 51, second eclipse 31, too weak once measured 19, depth not
   consistent 1. Nothing reached the deep tests, so the pixel test, LEO-Vetter and TRICERATOPS had nothing to run on.
3. **Known planets:** the sample holds 2 TOIs with a period, both confirmed young planets, and **both were missed**:
   - DS Tuc A b (TOI-200.01, Tuc-Hor, 45 Myr, 8.14 d, TOI depth 4,480 ppm): no peak near 8.14 d; the strongest peak
     was at 361.9 d (score 13.6). Folding the toolkit's cleaned light curve at the known period shows only about
     1,060 ppm left in the dip (the raw light curve shows about 890 ppm: DS Tuc B, 5" away, shares the pixels).
   - HIP 94235 b (TOI-4399.01, AB Dor, ~120 Myr, 7.71 d, 730 ppm): no peak near 7.71 d; about 160 ppm left after
     cleaning (about 600 ppm in the raw light curve), so the cleaning step takes away most of this shallow dip.
   With 0 of 2 found the recovery rate is not measurable from known planets alone (95% range 0-66%).
4. **Fake planets (planted in the same light curves, `inject.physical_draw`, 0.5-50 days):**

| Fakes | Planted | Found above the cutoff | Passed the gates |
|---|---|---|---|
| 0.7-4 Earth radii (as in TTS-0070) | 60 | 7 (12%, 95% range 6-22%) | 4 (7%, 3-16%) |
| 4-10 Earth radii (Neptune to Jupiter size, typical of young planets) | 40 | 13 (33%, 20-48%) | 4 (10%, 4-23%) |
| of those, orbits 0.5-3 d | 13 | 9 (42-87%) | 4 |
| orbits 3-10 d | 10 | 3 (11-60%) | 0 |
| orbits 10-50 d | 17 | 1 (1-27%) | 0 |

   For comparison, the same toolkit found 45% of 0.7-4 Earth-radius fakes around the quieter stars within 20 pc
   (TTS-0070). Of the 13 big fakes found, 9 then failed a cheap gate (second eclipse 4, light wavy between dips 3,
   odd/even 2), the same gates that stopped the 172 real signals.

## What this means

- No new planet candidate around these young stars, but the search is too weak here to call the stars planet-free:
  a typical young planet on an orbit longer than 3 days would most likely be missed.
- The weak spot is the young stars' own variability (fast spinning, big spots, flares). The toolkit's spot removal
  either removes much of the dip or leaves enough wiggle that the "light wavy between dips" and odd/even gates stop
  the signal. Fixing this changes how signals are found, so it is a testing-flow change (deep scorecard first); it is
  logged in the ledger's findings section, and slice 2 (Pleiades, Sco-Cen, Taurus, ρ Oph) should wait for it.

## Files

- `scripts/`: `ticmatch.py` (star list to TIC), `fetch.py`, `srch.py`, `triage.py`, `analyse.py` (cutoffs, gates,
  verdict rows), `toi_recovery.py`, `inject_run.py` (`RP_RE=4,10` for the big fakes), `record_inject.py`,
  `mastpatch.py` (MAST download route; does not touch the shared-cache size cap). Run from a work folder holding
  `list_all.csv` / `list_search.csv` (= `data/sample.csv`).
- `data/`: star lists, `light_curves.csv`, `numbers.json`, `toi_recovery.csv`, `injections.json` (0.7-4 Re),
  `injections_4-10Re.json`, and the raw search and triage output (`*.jsonl.gz`).
