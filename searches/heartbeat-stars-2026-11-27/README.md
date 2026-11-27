# Heartbeat stars near the south ecliptic pole: no sensitivity yet (2026-11-27)

**In plain words.** A "heartbeat star" is one of a pair of stars on a stretched-out (eccentric) orbit. Once per
orbit the two swing very close; the tide pulls the star briefly out of shape and its brightness gives a
short blip, often a small flash with a dip beside it, like a heartbeat on a hospital monitor. Between blips the light is
quiet. NASA's TESS pipelines look for dips (planets, eclipses), not for these blips, so heartbeat stars are
easy to miss. We looked for them among **210 hot stars** (A and F types, the ones where heartbeats are most
often seen) within 6 degrees of the south ecliptic pole, where TESS watches for years.

**Result: no heartbeat candidate, and this search could not have found one.** We learned why, which is the
useful part:

1. **Our planet checks throw out heartbeats.** We hid **24 fake heartbeats** (made with the standard tidal
   model of Kumar et al. 1995) in real light curves. The search spotted 13 of them, but **none** got through
   the project's planet-style checks: the dip that sits beside the flash looks like a "second eclipse", and
   the gentle wave around it fails the "flat between events" check. Every real signal failed the same way
   (218 new signals above the cutoff: flat-between-events check 143, second-eclipse check 71, odd/even 2, no real dip 2).
2. **Without those two checks, ordinary pulsating stars drown everything.** Most A/F stars pulse or vary by
   themselves every day or so. Such variation looks the same the right way up and upside down, so it fills
   the null run (the same search on dips) and pushes the cutoff up to a score of 470 (per season) and
   1280 (all data). The strongest fake heartbeat scored 530. So nothing, real or fake, can pass.
3. **A simple "lopsidedness" check does not rescue it.** A heartbeat's flash is often stronger than its dip,
   while pulsation is symmetric, so we compared the flash with the strongest opposite-sign box at the same period
   for the found fakes. The ratio ran from -0.2 to 5.5 (median 1.1); 6 of 13 fakes were not lopsided at all
   (ratio below 1), so such a check would throw out about half of real heartbeats.

So "nothing found" here means "not looked at properly yet", not "not there". The verdicts table records
every signal above the cutoff as *not measured* (no gate set that works for heartbeats yet), never as a pass or fail.

## What was done

| Step | What | Numbers |
|---|---|---|
| Sample | Gaia DR3 stars G < 11, BP-RP < 0.45 (about 6,700 K and hotter), within 6° of RA 90°, Dec -66.56°; TIC id from the TESS-SPOC sector 13 target list (3" match; MAST's star catalogue search timed out today) | 312 Gaia stars, **210** with a TIC id and TESS-SPOC light curves (`data/sample.csv`) |
| Known variables | VSX (via HEASARC) and Gaia DR3 eclipsing binaries within 2' of each star | 148 stars have a VSX entry nearby, 59 a Gaia eclipsing binary; none is a known heartbeat star |
| Search | Shared toolkit box search (`tools/transit/periodic`), light curve **flipped** so brightenings look like dips; periods 1-40 d; star-spot removal off (it could fold away a heartbeat); trial lengths set for a 2-Sun-radius star (about 2-8 h at 10 d) | 210 stars, 0 archive errors |
| Null | The identical search the right way up (dips) | 210 stars |
| Gates | `periodic_gates_v6` on the 2 strongest signals per score type per star above the frozen cutoff (same for real and null); planet size and transit length gates and the TOI/TCE match left out (they describe planets) | 513 real and 528 null signals vetted |
| Fakes | 24 heartbeats, P 2-30 d, eccentricity 0.3-0.7, 200-3,000 ppm, on 12 sample stars (seed 23) | found 13; pass planet gates 0; pass heartbeat set 8 (then all below that set's null cutoff) |

Planet gate set (the project's standard): cutoff 12.00 per season / 15.76 all data (frozen v6 per-season value; the all-data value was raised from 14.86 by one null signal, TIC 150272918 at 1.13 d); **513** real signals on 138 stars above it, 99 match the period of a catalogued variable within 2' (a loose match: ratios n/m up to 10), 196 are copies of a stronger signal, **218 new, 0 pass** (flat-between-events check 143, second-eclipse check 71, odd/even 2, no real dip 2).

Heartbeat gate set (planet set minus "second eclipse" and "flat between events"): own null cutoff 470 / 1280 (strongest passing null signal TIC 41362881 at 1.0118 d); **18** real signals on 6 stars above it: 2 match a nearby catalogued variable's period, 7 are copies, 5 fail the spin checks, and **4 pass every check, on 3 stars (TIC 167249549, 167416766, 179575669). All 4 are plainly pulsating stars**: folded at the search period the light is a regular wave, and the frequency spectrum shows one or two sharp pulsation peaks that the box search happened to line up with (`figures/passing_heartbeat_set.png`). They are not heartbeats; this is the gate set's weakness showing, not a find.

Side note: the search was set to 1-40 d, yet 3 of the 4 signals in the figure are reported at 0.56-0.57 d: the vetting step's period refinement (`vet.refine`) moved them to a harmonic. Harmless here, logged for the toolkit.

## What would make this work (queued in the ledger)
- Fit the heartbeat shape itself (a Kumar-model matched filter) instead of a box, so the dip beside the flash counts *for* the signal.
- Remove each star's own pulsation first (pre-whitening its strongest frequencies), then search.
- Measure the spin/pulsation period with the candidate's own blips cut out (as the toolkit already does for transits): 5 of the 13 found fakes failed the spin checks (G1_rot 4, G1_echo 1) on their own blips.
- Start with hot stars that do not pulse much (B stars, or A stars flagged constant by Gaia), where the null stays quiet.

## Files
- `scripts/sample.py` (sample), `scripts/known.py` (VSX + Gaia EB look-ups), `scripts/hb_search.py` (search, real and null),
  `scripts/hb_triage.py` (gates), `scripts/inject.py` (fakes), `scripts/asym.py` (lopsidedness check), `scripts/analyse.py` (cutoffs, numbers, verdict rows).
- `data/sample.csv`, `data/gaia_hot312.csv`, `data/numbers_planet.json`, `data/numbers_heartbeat.json`, `data/injections.jsonl`, `data/asym_injections.jsonl`.
- `data/run/`: raw search output (`bright_*`, `dip_*` = real and null search peaks; `tri_*` = gate results; `known_cones.json`), gzipped. `figures/passing_heartbeat_set.png`: the 4 signals that passed the heartbeat set, folded, with their frequency spectra.
- Light curves come back through `lccache` (TESS-SPOC); nothing bulky is stored here.
- Verdicts table: sample `heartbeat-af-south-cvz`.

AI assistance: the search, checks and this write-up were done by Claude (model id recorded in the verdicts table and `provenance.json`).
