# TTS-0159: Two eclipsing-star puzzles settled with Gaia DR4 snapshots (Gaia B10)

**Result:** Gaia DR4 settles the first puzzle and narrows the second. **TIC 306247349** (a very blue, probably hot
subdwarf star) is an eclipsing pair with the period TESS measured, 0.2861678 days (6.87 hours): Gaia's own
snapshots of this one star dim by 5-8% exactly at the eclipse times predicted from TESS, carried back about 8,000
orbits, so the eclipses are on this star and Gaia DR3's catalogued period (0.239391 d, also in VSX) is wrong.
**TIC 155486257**'s 1.19-day eclipses are not on any of the six neighbouring stars (G 12.8-17.5) that Gaia measures
cleanly; DR4 shows that the target is itself a close pair of stars 0.45" apart (G 13.69 and 15.90; DR3 listed one
star), and the eclipses belong to that pair, but which of the two cannot be told from Gaia snapshots, whose
brightness for such a tight pair is corrupted by blending. Neither star is a planet candidate (both were ruled out
as planets in TTS-0048 and TTS-0049); this is housekeeping on two eclipsing-star leads.

Gaia focus list item B10 (hourly ledger). Gaia DR4 became public on 2 Dec 2026.

## What was done

1. **Gaia DR4 ids** from the ARI Gaia mirror's `gaiadr4.dr3_neighbourhood` (ESA's own query service refused with
   "50 jobs in queue"). TIC 306247349: DR4 5347227965647133184 (same as DR3). TIC 155486257: DR3 5694312656607678464
   becomes DR4 5694312656610691328 (G 13.69, RUWE 2.5) plus a newly listed DR4 source 0.45" away,
   5694312656610691200 (G 15.90, RUWE 5.7). The TIC's GAIA column for this star holds the DR2 id
   (5694312656605517184). Neighbours within 60": `data/nb4_155486257.csv`.
2. **DR4 snapshots** (epoch photometry) from ESA's DataLink service (`scripts/ep.sh`, retries;
   `data/epoch_photometry/`, fetched `data/fetched_utc.txt`) for both targets, the 0.45" companion, and 10 neighbours
   of TIC 155486257 brighter than G 17.5 (2 did not arrive in time: not measured).
3. **TIC 306247349** (`scripts/fold306.py`, `scripts/depth306.py` -> `data/fold306.json`, `data/drops306.csv`):
   102 G snapshots, scatter 0.45%. Six are more than 5 sigma low. Folded on the TESS ephemeris (P = 2 x 0.1430839 d,
   primary eclipse t0 BTJD 2307.37309, from TTS-0049 `data/tic306247349_bls.txt`), five of the six fall within 4
   minutes of an eclipse centre: 3 at the primary (drops 6.1, 5.2, 5.4%) and 2 at the secondary (5.8, 8.2%); two
   more snapshots 6-7 minutes from centre show partial drops (1.5, 1.9%), as expected for 12-15-minute eclipses.
   The chance of five of six random low points landing that close to an eclipse is about 1 in 100,000. A scan of
   the Gaia data alone, not told the TESS answer, ranks 0.1430838 d (half the orbit, both eclipses stacked) first.
   At the DR3 period, 0.239391 d, the low points do not line up (scores in `data/fold306.json`). The one low point
   that fits neither eclipse (3.6% at BTJD 984.8) brightens in BP and RP at the same moment, so it is probably a bad
   snapshot.
   - The eclipses are nearly equally deep in Gaia's blue (BP) and red (RP) light, and the two eclipses are similar
     (5-8%). Snapshots are instants, so these are close to the true depths, larger than the 10-minute TESS images
     show. A hint only (five points): the two stars may have similar surface temperatures, which would fit two hot
     compact stars better than a hot subdwarf with a cool red-dwarf partner (that pair would show a heated-side
     glow, absent in TESS). Not measured further.
4. **TIC 155486257** (`scripts/tess155.py` -> `data/fold155.json`): the TESS eclipse times come from MIT QLP light
   curves (sectors 7, 8, 34, 61, 88, via lccache): P 1.190643 d (TTS-0048), primary 1.64% deep in the aperture at BTJD
   1492.593, secondary 0.92% at phase 0.507, eclipse about 1.5 h wide. Gaia snapshots of each nearby star were
   averaged inside the predicted eclipses:

| Gaia DR4 source | G | Distance | Snapshots in primary | Gaia dip in primary | Dip needed if this star were the source |
|---|---|---|---|---|---|
| 5694312686655887104 | 12.77 | 31.4" | 13 | 0.07 ± 0.04% | more than 2.4% |
| 5694312587886041600 | 16.52 | 21.7" | 12 | -0.10 ± 0.12% | about 27% |
| 5694312656605522688 | 16.15 | 40.6" | 11 | 0.08 ± 0.12% | about 20% |
| 5694312553526311168 | 16.34 | 49.5" | 12 | -0.12 ± 0.08% | about 23% |
| 5694312656605521536 | 16.75 | 42.4" | 12 | -0.02 ± 0.13% | about 34% |
| 5694312690965243264 | 17.45 | 59.2" | 12 | 0.07 ± 0.20% | about 61% |
| 5694312656610691328 (target) | 13.69 | 0" | 13 | not usable (scatter 2.3%) | about 1.9% |
| 5694312656610691200 (0.45" companion) | 15.90 | 0.45" | 2 | not usable (scatter 5.4%) | about 14% |
| 5694312690965249152 | 16.99 | 31.3" (0.4" from the G 12.77 star) | 1 | not usable (scatter 28%) | about 40% |

   "Dip needed" assumes the aperture holds the whole target pair and the whole neighbour, so the real need is
   larger. The six clean neighbours show no eclipse, so they are ruled out as the source. Left: the target pair
   (the likeliest; DR3's high RUWE of 7.8 is explained by the unresolved 0.45" companion), the faint source glued
   to the G 12.77 star, and stars fainter than G 17 (which would need eclipses deeper than about 40%). Not
   in Gaia DR4's eclipsing-binary list on the ARI mirror.
5. **Literature** (`tools/literature.py`, `literature/`, 2 Dec 23:00 UTC; ADS, SIMBAD, VizieR, VSX; the VizieR
   all-catalogue cone did not answer: not measured). TIC 306247349: no papers; rows in Gaia DR3 vari_eclipsing_binary
   and vari_classifier_result and VSX (all from Gaia DR3, period 0.239391 d). TIC 155486257: no papers about it;
   one row in the ATLAS variable-star catalogue (Heinze et al. 2018, 2018AJ....156..241H), class "dubious"
   (P(dubious) 0.94), no eclipse period. Nothing found is not proof that either result is new.

## Verdicts

Run `2026-12-02_gaia-dr4-b10-period-disagreements_e8d8e0` (8 rows; the G 17.45 neighbour arrived after the rows were written and is in the table above only, `scripts/record.py`): TIC 306247349
gaia.dr4_in_transit pass (primary and secondary), pixel.host pass, novelty.gaia_dr4_lists info (DR3 period wrong);
TIC 155486257 pixel.host unmeasured (which star of the pair), pixel.faint_neighbour info (1 source not excluded),
gaia.dr4_id_match info for both.

## Worth following up

- TIC 306247349: a hot star in a 6.9-hour eclipsing pair with two similar 5-8% eclipses and no heated-side glow is
  unusual. A spectrum (is it really a hot subdwarf? what is the partner?) would decide it; that is outside the
  project. Not a planet, no case opened.
- TIC 155486257: which star of the 0.45" pair eclipses needs high-resolution imaging; not possible with public data.

## Suggested test improvements

None. (Note for the ledger, not a test change: Gaia DR4 snapshots of a pair closer than about 1" are unusable for
this kind of check, and Gaia's own catalogued EB periods from DR3 can be aliases; neither changes a vetting gate.)

Files: `scripts/` (run order `ep.sh`, `fold306.py`, `depth306.py`, `scan155.py`, `tess155.py`, `record.py`;
`tess155.py` needs `LCCACHE_ROOT`), `data/`, `literature/`, `provenance.json`.
