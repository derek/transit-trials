# TTS-0178: Did the star itself dim when Gaia looked during a predicted dip? (Gaia B25, test N6 on cases TTC-0026 to TTC-0041)

**Result:** Gaia DR4's dated brightness snapshots agree with TESS on 8 of the 16 newer cases and contradict it on none.
For 8 cases (Waltz, Anchor, Beacon, Pendulum, Cinder, Chorus, Glare, Huddle, all eclipsing stars) Gaia caught the star
at least once during a predicted eclipse and it was dimmer by about the TESS depth or more, at more than 3 sigma: 12
of the 20 dips we could measure pass, none fails. The other 8 cases are *unmeasured*: no Gaia snapshot is surely inside
a dip (Tandem, Limbo), the dip is too shallow for single snapshots (Sidecar, Tremor, Mimic, Stutter), TESS gave no
schedule with an error bar (Outsize), or the system is too complicated to attempt (Quartet). Unmeasured is never a pass.
Information only: test N6 is not yet an official vetting test, so no case changes tier.

Gaia B25 in the hourly ledger; it finishes what [TTS-0150](../TTS-0150/README.md) did for TTC-0001 to TTC-0025.

## What was done

1. **Gaia DR4 snapshots from the bulk files, not ESA's DataLink.** ESA's DataLink service (the source TTS-0150 used)
   answered "empty reply" on 5 Dec 2026 at 03:40 UTC, so each star's DR4 epoch photometry was read from ESA's DR4
   bulk Parquet files (`cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/`), the same data release, by the
   HTTP-range method of TTS-0151 (`scripts/locate.py`, `scripts/rr.py`, `scripts/fetch.py`). All 16 stars were found
   (74 to 117 snapshots each, `data/epoch_photometry/`). DR4 ids come from `searches/TTS-0148/data/dr4_ids.csv`.
2. **Schedules:** for the 9 eclipsing cases (TTC-0026 to TTC-0034) a box search on the TESS light curve gave starting
   times, then the TTS-0150 method (`docs/gaia_dr4_n6_windows/ephem.py`) measured each eclipse's time per sector and
   fitted a straight line with its error bar (errors scaled up when the sector times scatter). For the single-dip
   cases Outsize, Sidecar, Limbo and Tremor the same was done. Triple-star cases add twice their timing-swing size to
   the allowed range (from each case page). Outsize has only 1 season group at 7 sigma, so no schedule: unmeasured.
   Files: `data/inputs_all.yaml`, `data/ephem_all.json`.
3. **No forecast list was needed.** TTS-0150 used a list of predicted Gaia look times made before release. Here the
   snapshots DR4 really has are used directly: a snapshot counts as *in dip* only if it is inside the dip for every
   schedule the errors allow (3 sigma plus the timing swing); *unsure* or *window too wide* snapshots never count.
4. **Test N6** (frozen 26 Nov 2026), same arithmetic as `searches/TTS-0150/scripts/n6_all.py`: pass if the in-dip
   snapshots show at least 2/3 of the expected TESS depth at more than 3 sigma; fail if under 1/3 at 3 sigma; otherwise
   unmeasured. The normal brightness uses only snapshots outside every dip of the case; the noise is their robust
   spread. `scripts/n6_direct.py` does this; verdict rows: `scripts/record.py` (24 rows, test `gaia.dr4_in_transit`).
5. **Not run** (`scripts/not_run.py`, `data/not_run.json`): Mimic and Stutter, whose dips are 0.05 and 0.18 times one
   snapshot's scatter; Quartet (two eclipsing pairs in a four-star system).

## Results

Depths are how much dimmer the star was in the in-dip snapshots (Gaia G band) against the TESS depth expected at
those moments (the smallest depth anywhere in the allowed timing range, so the pass line is not set too high).
Source: `data/n6_results.json`.

| Case | Dip | Snapshots surely in a dip | Gaia dimming | TESS expected | N6 |
|---|---|---|---|---|---|
| Waltz (TTC-0026) | primary | 7 | 21.67 ± 0.94% | 5.89% | pass |
| Waltz (TTC-0026) | secondary | 2 | 3.02 ± 1.69% | 1.39% | unmeasured (dip too shallow or too noisy) |
| Anchor (TTC-0027) | primary | 4 | 2.39 ± 0.18% | 0.94% | pass |
| Beacon (TTC-0028) | primary | 3 | 3.55 ± 0.11% | 1.83% | pass |
| Beacon (TTC-0028) | secondary | 2 | -0.17 ± 0.13% | 0.48% | unmeasured (dip too shallow or too noisy) |
| Tandem (TTC-0029) | primary | 0 | | | unmeasured (timing window as wide as the dip; 3 unsure, 6 window too wide) |
| Tandem (TTC-0029) | secondary | 0 | | | unmeasured (timing window as wide as the dip; 3 unsure, 3 window too wide) |
| Pendulum (TTC-0030) | primary | 5 | 2.62 ± 0.12% | 2.91% | pass |
| Pendulum (TTC-0030) | secondary | 7 | 1.63 ± 0.10% | 2.06% | pass |
| Cinder (TTC-0031) | primary | 1 | 3.16 ± 0.64% | 0.42% | pass |
| Cinder (TTC-0031) | secondary | 0 | | | unmeasured (timing window as wide as the dip; 1 unsure, 2 window too wide) |
| Chorus (TTC-0032) | primary | 1 | 12.52 ± 0.46% | 9.78% | pass |
| Chorus (TTC-0032) | secondary | 2 | 8.74 ± 0.33% | 5.72% | pass |
| Glare (TTC-0033) | primary | 5 | 13.22 ± 0.10% | 8.77% | pass |
| Glare (TTC-0033) | secondary | 4 | 1.44 ± 0.11% | 1.54% | pass |
| Huddle (TTC-0034) | primary | 3 | 14.64 ± 0.47% | 11.84% | pass |
| Huddle (TTC-0034) | secondary | 3 | 3.32 ± 0.47% | 2.84% | pass |
| Outsize (TTC-0036) | transit | | | | unmeasured (no schedule with an error bar from TESS) |
| Sidecar (TTC-0037) | transit | 1 | 0.37 ± 1.14% | 0.42% | unmeasured (dip too shallow or too noisy) |
| Limbo (TTC-0039) | transit | 0 | | | unmeasured (no snapshot surely inside a dip; 0 unsure, 0 window too wide) |
| Tremor (TTC-0041) | transit | 2 | 0.51 ± 0.20% | 0.41% | unmeasured (dip too shallow or too noisy) |
| Mimic (TTC-0038) | | | | | not run (no schedule run; depth is only 0.05 times one snapshot's scatter) |
| Stutter (TTC-0040) | | | | | not run (no schedule run; depth is only 0.18 times one snapshot's scatter) |
| Quartet (TTC-0035) | | | | | not run ( two eclipsing pairs (13.62 d and 10.39 d) of a four-star system; not attempted) |

**Notes:**
- **Anchor** shows one eclipse per orbit: the search's "second" eclipse landed on a whole number of periods from the
  first, so it is the same dip and is counted once.
- **Cinder's** pass rests on one snapshot (3.2 ± 0.6% against 0.4% expected in the worst-timed case), so it is weak
  support, like Ember's single snapshot in TTS-0150.
- **Tandem** (3 timing groups, error bars tripled, timing window about 2 hours against a 3-hour dip) and **Limbo** have no
  snapshot surely inside a dip. **Sidecar** and **Tremor** have one or two snapshots in a dip but the dip is under the
  snapshots' scatter: Tremor shows 0.51 ± 0.20% against 0.41% expected (2.5 sigma, short of the 3-sigma pass line).
- The two ruled-out cases here (Outsize, Mimic) both came out unmeasured, so again no control
  case says how often N6 would pass a dip that is really on another star (that is ledger item Gaia B3).

## Limits

- Gaia's G band is bluer than TESS's, so eclipse depths can differ for that reason alone; N6 has no upper limit, so a
  deeper Gaia dip passes. For eclipsing stars the snapshot scatter includes the eclipses themselves.
- Schedules are carried back 3 to 8 years from the TESS data; the timing-swing allowance for triples is twice the
  fitted swing, not a full three-star model.
- Escort (TTC-0042) is not here: its own Gaia DR4 checks are in its case folder.

## Hunch

Hunch: none this run. (Eight passes on eclipsing stars were expected: a deep eclipse is easy for Gaia to see, so N6
says little for them. It is the shallow planet-like dips where N6 could matter, and Gaia's snapshots are too few and
too noisy for all four we could try.)

## Re-run

```bash
python3 searches/TTS-0178/scripts/locate.py sizes.txt loc.csv && python3 searches/TTS-0178/scripts/fetch.py   # bulk files
python3 docs/gaia_dr4_n6_windows/ephem.py searches/TTS-0178/data/inputs_all.yaml out_ephem.json
python3 searches/TTS-0178/scripts/n6_direct.py data/ephem_all.json data/inputs_all.yaml data/epoch_photometry out.json
```
(Starting values: a box search near the case page's period, `scripts/starts_planets.py` for the single-dip cases; the
eclipsing cases' starts were made the same way inline and are saved in `data/inputs.yaml`.)

## Suggested test improvements

None.
