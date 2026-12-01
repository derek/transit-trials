# TTS-0128: small planets around red dwarfs near the north ecliptic pole, re-searched with today's toolkit, slice 4 (no candidate)

**In plain words:** we searched the next 16 red dwarfs from planet run 1 ([TTS-0003](../TTS-0003/), 25 Nov 2026)
again, this time with the shared toolkit (DIPLO) and today's frozen vetting tests. **No candidate.** Three stars had
signals above the noise bar. On TIC 332477926 the strongest one is the known NASA planet candidate TOI-1754.01
(16.21 days), which the search finds easily. The four new signals are all very shallow (110-200 parts per million)
and short (under 1.5 days), and each fails at least one cheap check: two on TIC 332477926 look different from one
part of the data to another, one on TIC 219776641 shows a second, shallower dip halfway between the main ones (the
mark of two stars eclipsing each other, or of the star's own wobble), and one on TIC 230376668 sits on light that is
not flat around the dip and is not seen in more than one season. The search found 9 of 10 planted fake planets, and
the tests kept 8.

Run 1 December 2026 by Claude (model `claude-opus-5-5`) for Derek (hourly discovery search). Verdict rows: sample
`mdwarfs-nep-rerun-s4` in the shared verdicts table (runs `2026-12-01_mdwarfs-nep-rerun-s4_10901a` real,
`_ce2b9a` upside-down, `_f20d38` fake planets). Two earlier runs from this search, `_ba0b19` and `_d3c0d3`, were
written while the real-data gate step was still running and are marked superseded (`vd.supersede`); the cutoff and
fake-planet numbers did not change.

## What was searched

| | |
|---|---|
| Sample | 16 stars (`data/sample.csv`): the next 16 brightest (T mag 11.66-11.85, 3,260-3,890 K) of the red dwarfs near the north ecliptic pole with 20+ TESS sectors that planet run 1 searched; the first 16 rows of [TTS-0121](../TTS-0121/)'s `data/not_yet_searched.csv`. Verdicts table checked before the run: none had been searched by any sample other than planet run 1 |
| Not searched yet | 273 stars, `data/not_yet_searched.csv` (brightest first) |
| Data | TESS-SPOC light curves through the shared cache (`lccache`); 16 of 16 searched, 0 unmeasured, 0 search or gate errors |
| Method | Same scripts as [TTS-0121](../TTS-0121/) (DIPLO 0.2.0 from `requirements.lock`), changed only in sample name, folder and the fake planets' seed (128). Frozen cheap gates `calibration/periodic_gates_v7.yaml`. Signals per star and the null cutoff from `pipeline.candidate_rows` / `pipeline.null_cutoffs`, the same code for real and upside-down rows |
| Known-object lists | TOI list fetched 2026-12-01T07:17:51Z, CTOI 2026-12-01T07:17:52Z, NASA confirmed planets 2026-11-30T22:11:59Z, T16 2026-11-26T20:49:44Z, SPOC TCE table (file date 2026-11-26T02:54:23Z) (`data/known_lists_fetched.json`); period ratios n/m up to 10 |
| Run time | install ~2 min; search 26 min (18:50-19:16 UTC, 4 processes, fakes alongside); gates 21 min (19:16-19:37 UTC); whole run ~60 min |

## What happened (numbers from `numbers.json`)

1. **Noise baseline (upside-down null, the same 16 stars, the same code):** 139 upside-down peaks vetted. The best
   upside-down signal passing every other gate scored 9.97 (TIC 233683153, 5.17 d), below the frozen cutoffs
   (12.0 per season, 14.86 all data), which stand.
2. **Above the cutoff:** 11 real search rows (of 138 vetted), which are 5 separate signals on 3 stars. One matches
   NASA's lists: TIC 332477926 at 16.21 d is TOI-1754.01 (also many SPOC TCEs); not ours to claim.
3. **The four new signals** are not on NASA's lists and each fails the cheap checks:

| Signal | Period | Depth | Score | Failed checks |
|---|---|---|---|---|
| TIC 332477926 | 1.474 d | 203 ppm | 16.9 | looks different in different parts of the data (G1b_consistency 0.43), one season only (G1_seasons 1.23 vs > 2) |
| TIC 332477926 | 1.247 d | 144 ppm | 16.5 | looks different in different parts of the data (G1b_consistency 0.27) |
| TIC 230376668 | 0.530 d | 112 ppm | 17.3 | light around the dip not flat (G1_oot 3.47), not seen in more than one season (G1_seasons -1.72) |
| TIC 219776641 | 0.514 d | 118 ppm | 16.8 | second dip halfway between (G1_sec 6.71), light around the dip not flat (G1_oot 18.98) |

The two signals on TIC 332477926 share the star with TOI-1754.01, whose dips were not removed before searching for
more, so they are most likely leftovers of it or of the star's own variability. No deep tests, TRICERATOPS or
literature look-up were run (nothing here is claimed as new).

**Noted, below the cutoff:** TIC 233683153 (3,260 K, 0.38 Sun radii) shows a single dip about 2.1% deep and ~4-6 hours
long at TESS time BTJD 1776.94 (scores 13.5 at 398 d and 18.3 at 150.7 d, the latter a copy resting on the same one
dip; both fail the "at least two dips" check G2_ntr). On a star this small that depth would mean a Saturn-sized
object if real. NASA's pipeline lists long-period signals at 250.2 and 1,424.6 d on this star, at other times
(epochs BTJD 1734.81 and 1916.84). The upside-down copy of this star also has a 0.53% one-off feature, so its light
curve carries large one-off glitches. A periodic search cannot test one dip, so it goes to the queue as a
low-value single-dip check (ledger), not a lead.

## How sensitive the search is (fake planets, `data/injections.json`)

10 realistic fake planets (limb-darkened, random crossing point up to 0.9 of the star's radius, 1-4 Earth radii,
1-30 days, sized for red dwarfs) planted into these stars' own light curves and run through the same search and
gates (seed 128).

| | Planted | Found above the cutoff | Also passed every cheap gate |
|---|---|---|---|
| All | 10 | 9 (95% range 60-98%) | 8 (49-94%) |
| 1-2 Earth radii | 6 | 5 (44-97%) | 5 (44-97%) |
| 2-4 Earth radii | 4 | 4 (51-100%) | 3 (30-95%) |

The one fake missed was the smallest, 1.26 Earth radii at 16.8 days (407 ppm) on TIC 198412174: its peak scored
14.1, just under the 14.86 cutoff. The one fake the tests lost was 2.55 Earth radii at 12.0 days on TIC 332477926
(score 79.1), which failed the flatness test (G1_oot); that star also carries TOI-1754.01, whose dips sit in the same
light curve.

## Suggested test improvements

none. (The one fake lost to the flatness test G1_oot adds 1 of 10 to the existing ledger finding on that gate, as in
TTS-0121; a single loss is inside the 95% range and is not a new weakness.)

*Correction (TTS-0131, 1 Dec 2026):* BTJD 1776.94 above is the 150.7-day signal's reference time, not the time
of the dip; TESS has no data then. The single dip all three long-period signals rest on is at BTJD 3434.61, in the
first hours of sector 78, and TTS-0131 shows it is a start-of-sector glitch (see `searches/TTS-0131/README.md`).
