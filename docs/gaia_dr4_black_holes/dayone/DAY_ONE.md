# Gaia DR4 day one: run order (written 30 Nov 2026, before release)

ESA says DR4 comes out **2 Dec 2026 at about 12:00 CET = 11:00 UTC = 3 AM Pacific**. Our scheduled start is
12:00 UTC (4 AM Pacific). This page is the order to run things in, so the fast results come first and nothing
breaks for a missing package. It changes no search rule: every gate, cutoff and plan stays as frozen
(`../blackholes/prereg_bh_v1.yaml` + addendum, hashes in `../blackholes/HASHES.txt`; `PLAN.md` for Searches 1-3).

## 0. Setup (2 minutes)
```bash
pip install -q numpy pandas scipy astropy pyyaml        # fresh cloud sessions lack scipy and astropy (found 30 Nov)
cd /mnt/project-files/discovery-gaia-dr4
python3 -I dayone/dayone_bh.py selftest                  # DR3 rehearsal numbers reproduced; fail-closed checks
python3 -I scripts/mirror_probe.py                        # which servers carry DR4 -> mirror_status.json
```
If `mirror_probe` says nothing is live: wait and re-run every 30 minutes for the first 3 hours (ESA is often slow on
release day), then fall back to the 6-hour retry in the scheduled task. Never judge anything on partial data.

## 1. Search 4, black holes: first (minutes)
Only the orbit table is needed, filtered at the archive (fM > 0.3 Msun), so this runs before any big download.
```bash
OUT=/mnt/project-files/discovery-gaia-dr4/blackholes/dr4_run
python3 -I dayone/dayone_bh.py run --release dr4 --out $OUT 2>&1 | tee -a $OUT.console
```
Watch the output with Monitor for lines containing `ALERT` and **post each one to the project chat at once**, in
plain words, before the full report (see "Alerts" below). Rehearsed 30 Nov on live DR3 data: 21 seconds end to end,
all 39 known answers right and identical to the 28 Nov rehearsal.

Exit codes: 0 done; 1 outage (unmeasured, nothing judged); 2 a frozen file changed (stop, tell Derek); 3 recovery
test failed (the frozen plan says stop and report which gate; never loosen anything).

Then start the slow part straight away:
```bash
python3 -I dayone/dayone_bh.py gb5 --release dr4 --out $OUT --ids survivors     # ~2.5 min per star, 4 cores
```
and the 300-orbit control (the plan's null run; ~13 h on one machine). Split it over parallel cloud sessions: ask
the coordinator for 3 extra threads, each running one shard on the same `$OUT` folder:
```bash
python3 -I dayone/dayone_bh.py gb5 --release dr4 --out $OUT --ids control --shard K/4   # K = 1, 2, 3, 4
python3 -I dayone/dayone_bh.py control-summary --out $OUT                                # when all four are done
```
Nothing is called Vetted until the control summary exists. Record verdict rows (`bh.GB0`-`bh.GB6`, `verdict`)
with `vd.Run(sample='gaia-dr4-bh', threshold_version='prereg_bh_v1')` as in `../blackholes/dr3_rehearsal/write_verdicts.py`.

## 2. Search 2 (wobble planets) and Search 3 (our own stars' companions): same table family, minutes
Same orbit table, other mass end, plus `nss_masses` (new in DR4) and our 8 hidden-companion stars in
`companion_predictions.md`. Ids only through `dr3_neighbourhood` (`lc.gaia_dr4_for_tic`).

## 2b. Searches 5-6 (giant planets and brown dwarfs by wobble): after Search 4, minutes then hours
Added 30 Nov 2026 by the thread that wrote these plans. Frozen plans (public copies in `docs/gaia_dr4_wobble/`): `../giants/prereg_gp_v1.yaml` (Search 5, companions
under 13 Jupiter masses, with a TESS transit check) and `../browndwarfs/prereg_bd_v1.yaml` (Search 6, 13-80 Jupiter
masses); known answers `../wobble/known_answers_v1.yaml`; hashes in `../wobble/HASHES.txt`. They make Search 2's
planet/brown-dwarf part concrete and share one download (orbits with fM < 0.02 Msun, the light end; Search 4 takes
the heavy end). Run them once Search 4's first pass has finished, so the black-hole search stays first:
```bash
OUT=/mnt/project-files/discovery-gaia-dr4/wobble/dr4_run
python3 -I dayone/dayone_wobble.py selftest                                   # gate tests + frozen-file check
python3 -I dayone/dayone_wobble.py run --release dr4 --out $OUT 2>&1 | tee -a $OUT.console
```
Same exit codes and `ALERT` lines as Search 4 (watch with Monitor, post each to the project chat). The first pass
alerts on at most the 10 nearest new stars per search (no DR3 orbit, no known companion); every other star at Weak
candidate or better is listed in `$OUT/candidates.csv` and `REPORT_gp.md` / `REPORT_bd.md`, and counted in the `done`
line. Rehearsed 30 Nov on live DR3 orbits (`../wobble_dr3_rehearsal/`): recovery test right, first pass about 5.5
minutes including 594 neighbour look-ups (DR4 will have more stars, so expect longer).

Then the slow parts, in this order (each can be split over parallel sessions with `--shard K/N`, like Search 4's GB5):
```bash
python3 -I dayone/dayone_wobble.py transits --out $OUT                         # TESS transit windows (label), ~1 min/star
python3 -I dayone/dayone_wobble.py slow --release dr4 --out $OUT --ids survivors   # own refit W6 + epoch RVs W4, ~2.5 min/star
python3 -I dayone/dayone_wobble.py control-ids --release dr4 --out $OUT        # 100 single stars for the W6 null run
python3 -I dayone/dayone_wobble.py slow --release dr4 --out $OUT --ids control --shard K/4
python3 -I dayone/dayone_wobble.py control-summary --out $OUT
```
`slow` on survivors runs nearest-first; if there are more survivors than fit in a day, run the planet range and the
M dwarfs first and say how many are still queued. Nothing is called Vetted before `W6_CONTROL.md` exists. A `transits`
LEAD (a TESS dip inside a predicted window) is posted at once and then goes to the usual single-dip vetting
(toolkit unchanged). Record verdict rows with `vd.Run(sample='gaia-dr4-giants' | 'gaia-dr4-browndwarfs',
threshold_version='prereg_gp_v1' | 'prereg_bd_v1')`, tests `gp.W0`-`gp.W6`, `bd.W0`-`bd.W6` (register them in
tests.csv first). Wording: "giant-planet candidate" / "brown dwarf candidate" only; no "b" names.

## 3. Search 1 (Gaia light curves): last, hours
Light curves are DataLink only (7.2 TB in all; the per-CCD set 23 TB), one star at a time. Start with tier 1
(`../search1_tier1/`), through `lccache.cached_url`, bulk on local session disk, not the project folder (10 GB cap).
DR4's own `vari_planetary_transit` and `vari_eclipsing_binary` are novelty checks (GA0b).

## Alerts
`dayone_bh.py` writes every alert to `$OUT/alerts.jsonl` and prints `ALERT [kind] ...` at once:
- `candidate`: a new star reached Weak candidate (cheap gates, light budget, neighbour check passed; the recovery
  test passed first). Post: "New black hole candidate (Weak candidate): Gaia DR4 <id>, dark mass at least N Suns.
  Not yet checked: our own refit, the expensive checks, the literature." It also says whether the Gaia team's own
  black-hole table (`bh_two_body_orbit`, new in DR4) already lists it; if so it is not new.
- `halt`: the recovery test or the frozen-file check failed. Post it and stop Search 4.
- `outage`: no data; post once, retry later.
- `done`: the first pass finished; post the result line and attach `REPORT.md`.
Optional: set `DAYONE_ALERT_CMD` to any command that should also receive each alert as JSON.
A candidate that reaches Vetted, or looks Zenodo-worthy: flag Derek (he uploads; template in `../zenodo-template/`).

## Wording
Candidate, never "black hole confirmed", "discovered" or "validated". Tiers: Strong candidate, Vetted, Weak
candidate, Unconfirmed signal, Ruled out. Derek is not an astronomer: plain words, result first.
