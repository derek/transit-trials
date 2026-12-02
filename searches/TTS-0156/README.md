# TTS-0156: does Gaia DR4 see the giant planet suggested for GJ 82?

**Result: Gaia DR4 shows no sign of a companion around GJ 82 (TIC 445501347).** A 2026 paper (Destriez et al.,
arXiv:2610.31006) listed this nearby red dwarf as a possible giant planet on a wide orbit, from a small excess wobble
in Gaia's previous release (DR3). In DR4, which covers twice as many years, Gaia found no orbit and no curved path
for the star, and the extra wobble is gone: by both of our measures, GJ 82 now looks like an ordinary single star
next to about 1,000 similar stars in the same part of the sky. This does not rule out a planet. A light planet or one
on a very wide orbit could still hide below what DR4 can see. But the hint that put GJ 82 on the list has not
grown with more data, which a real planet's wobble usually would.

This is a check of someone else's suggestion, not a new search: no new stars were searched.

## Background

GJ 82 (V596 Cas, Gaia DR3 505516521175942784) is a flaring red dwarf 13.1 pc away. Our deep tests on a 14.8-hour
dip signal on this star ruled that signal out on 1 Dec ([TTS-0123](../TTS-0123/)); the paper turned up in that
search's literature look-up.

Destriez et al. 2026 (paper V of "Searching for substellar companion candidates with Gaia", table row CNS5 509)
give GJ 82 an astrometric significance of 2.9 sigma from its DR3 RUWE, and 0.6 sigma from the Hipparcos-Gaia proper
motion anomaly. 2.9 sigma is exactly their detection threshold, and their conclusion is "GP cand" (giant planet
candidate; 71 such stars in the paper). RUWE measures how badly a single, straight-line motion fits a star's
positions: a wobbling star fits worse, so its RUWE is higher.

## What we checked (Gaia DR4, released 2 Dec 2026)

| Check | Result | Source |
|---|---|---|
| Which DR4 star is GJ 82 | DR4 505516521179697792: a new id, 153 mas from the DR3 position after allowing for motion (`dr3_neighbourhood`, probable match) | `data/gj82_dr3_neighbourhood.csv` |
| DR4 companion solutions | **none**: no row in the orbit, acceleration, multiple-orbit, non-linear spectroscopic, resolved-pair, masses, flux-variability-induced-motion or RVS orbit tables, and not on Gaia's own list of 9,595 exoplanet candidates | `data/gj82_dr4_tables.json` |
| DR4 RUWE | **1.065** (DR3: 1.309). DR4's excess noise 0.046 mas (DR3: 0.235 mas) | `data/gj82_dr4_AllSourceAstrometry.csv`, `data/gj82_dr3_gaia_source.csv` |
| Is that RUWE unusual? | No. It is higher than 66% (63-69%) of 1,021 stars within 1 magnitude of GJ 82 in the same patch of sky, and higher than 84% (77-89%) of the 132 red ones (BP-RP above 2) | `data/numbers.json` (`share_lower_ruwe4_*`) |
| Did the star's motion change between DR3 and DR4? | A slow orbit bends a star's path, so the two releases would measure different speeds across the sky. GJ 82's changed by 0.098 and 0.044 mas/yr (east, north). That looks like 4.7 sigma on the published errors, but the same comparison stars show a median of 5.4 sigma: the errors are too small by about 2.4-2.8 times and the two releases are offset slightly. After calibrating on those stars, GJ 82's change is 1.2 sigma, and 44% (41-47%) of the stars change as much | `data/numbers.json` (`gj82.snr_*`, `comparison`, `share_pm_change_at_least_gj82`) |
| Control: do real companions stand out on these two measures? | Yes. DR4 gives 241 of the 1,021 comparison stars an orbit or acceleration solution. Their median RUWE sits at the 81st percentile and their median motion change at the 85th, against the 40th and 41st for the rest. 42% (36-48%) of them are in the top 10% on one measure or the other, against 6% (5-8%) of the rest. GJ 82 is in the top 10% on neither | `data/numbers.json` (`control`), `data/comparison_dr4_companion_solutions.csv` |

What would a planet do? A rough estimate, not a measured limit: one Jupiter mass around a 0.38-Sun star at GJ 82's
distance would move the star by about 0.19 mas at 1 au (a 1.6-year orbit), 0.38 mas at 2 au (4.6 years) and
0.57 mas at 3 au (8.4 years) (`data/numbers.json`, `estimate_jupiter_wobble_mas`). That is several times DR4's
remaining excess noise of 0.046 mas, which suggests a Jupiter-mass planet with a period of up to a few years would
have shown up. Lighter planets, orbits much longer than DR4's 5.5 years, and orbits seen nearly face-on are much
harder to see. We did not fit DR4's individual position measurements ourselves or plant fake wobbles, so we
give no formal mass limit (not measured).

Two caveats on the comparison stars. They are the stars in the same Gaia DR3 bulk file (about 8 square degrees
around GJ 82) that kept the same id in DR4; the 54 whose id changed (5%) are left out, and these tend to be
fast-moving nearby stars like GJ 82 itself. They are also mostly more distant, bluer stars than GJ 82, so the
red-star numbers (132 stars) are the closer match.

DR4's speed measurements (radial velocities) cannot test a planet like this: 21 measurements, whose average is known to
0.37 km/s (each single one to roughly 1.3 km/s), while a Jupiter at 1 au would swing the star by only about 0.05 km/s. DR4's goodness of fit for them
(3.4) stays under the Katz et al. 2023 variability cut of 4.

## Verdict

Destriez et al.'s giant planet candidate is theirs, not ours, so it gets no tier on our ladder. What we can say:
**Gaia DR4 does not support it.** The DR3 wobble excess that put GJ 82 just over their threshold has not
grown with twice the data, which a real planet with a period of a few years usually would. One possible
explanation for the DR3 excess is the star's flaring and spots: flares shift where the star's light appears to
come from, and Gaia classes the star as variable (SOLARLIKE). The paper's own activity check concluded that activity
is unlikely to explain the excesses across its sample, so this stays an open question, not a finding.

Verdict rows: run `2026-12-02_gj82-dr4-companion-check_bebb36` (`gaia.dr4_id_match` info, `gaia.dr4_ruwe` pass,
`gaia.dr4_nss` info: none), written by `scripts/record.py`.

Not shared outside the project. Not Zenodo-worthy: a non-detection about someone else's candidate.

## Suggested test improvements

One idea, not a fix: the project's `gaia.pm_anomaly` test only works for stars Hipparcos measured. A **DR3-to-DR4
motion change, calibrated on nearby stars of similar brightness** works for any star in both releases, needs only
the bulk files, and the control here shows it picks out stars with real companions (85th vs 41st percentile).
It could be a cheap companion check for future cases. It needs its own frozen cutoff and known-answer tests
before it is used to judge anything, so it is suggested only.

## Files

- `scripts/fetch.py`: finds GJ 82's DR4 id, reads every DR4 table that could hold a companion sign, and reads DR3 and
  DR4 for the comparison stars. DR4 from ESA's bulk Parquet files by range reads (`scripts/bulk_dr4.py`, copied
  unchanged from `discovery-gaia-dr4/dayone/` in the project folder); DR3 from the bulk CSV
  `GaiaSource_057431-057578.csv.gz` (223 MB, not kept; ESA's query service refused with "429, 50 jobs in queue").
  Run: `python3 fetch.py <that csv.gz> ../data`.
- `scripts/analyse.py`: the two comparisons and the control; writes `data/numbers.json`.
- `scripts/record.py`: the verdicts rows.
- Python 3.13 with pandas, numpy, pyarrow, requests (and healpy for the id look-up). No DIPLO code is used: nothing
  here touches a light curve. About 30 minutes, most of it reading the paper and writing up.
