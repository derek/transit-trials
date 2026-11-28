# Gaia's own transit candidates, checked with TESS (27 Nov 2026)

**In plain words:** the Gaia satellite, while measuring star positions, also caught some stars
dimming briefly and regularly, the way a star does when a planet crosses it. Gaia DR3 lists 214
such stars (`vari_planetary_transit`; Panahi et al. 2022, A&A 663, A101). Gaia sees each star only
a few dozen times over three years, so its periods can be wrong and some candidates are noise.
TESS watches the same stars almost continuously for weeks. We asked, for every one of the 214:
is it already known, and if not, does TESS see the dip?

**Result: no new candidate passes our gates.** 185 of the 214 stars already host a known planet
or planet candidate. Of the other 29, TESS rules out Gaia's dip at Gaia's period on 14, sees an eclipsing pair of
stars (or a variable star) on 10 of the rest, and has never looked at 2. Two stars show a clean,
giant-planet-sized dip on the right star that fails only our size limit, which is set for small
planets; they are listed below as **leads**, not candidates.

## What was done, cheapest first

| Step | What | Result |
| --- | --- | --- |
| 1 | Gaia DR3 id -> DR2 id (`gaiadr3.dr2_neighbourhood`) -> TIC star with that DR2 id within 15" | all 214 matched by id (`scripts/s01_sample.py`) |
| 2 | Already known? TOI, CTOI, NASA confirmed planets, T16 (`tools/transit/known.py`), SPOC TCEs, at period ratios n/m up to 10 | **185 known hosts**, 29 unlisted (`scripts/s02_known.py`; lists fetched: TOI 2026-11-27T03:08Z, CTOI 2026-11-27T03:27Z, TCE file 2026-11-26, T16 2026-11-26T20:49Z, NASA 2026-11-26T21:00Z; `data/known_fetched_utc.json`). No star had verdict rows before this run. |
| 3 | Light curve for the 29: TESS-SPOC if any, else QLP, else our own photometry from TESS image cutouts (TESScut, `scripts/s05_tesscut.py`) | 8 SPOC, 15 QLP, 1 QLP new-format (DET_FLUX), 3 cutout, **2 never observed by TESS** (TIC 180140238, 276856449: unmeasured) |
| 4 | Direct check at Gaia's period: box fit within 0.5% of Gaia's period, real and upside-down light curve (`scripts/s04_gaia_period.py`) | TESS sees a dip there on 12 stars; on 14 the 3-sigma depth limit is under a quarter of Gaia's depth (`data/gaia_period_check_all.csv`) |
| 5 | Full toolkit search, 0.5-100 d, real + upside-down (`tools/transit`, `scripts/srch.py`), cheap gates `periodic_gates_v6` (`scripts/triage.py`) | own null: no upside-down signal beat the frozen cutoffs (best 10.1 coherent vs 14.86), so the frozen cutoffs stand. 109 signals above cutoff on 15 stars; 4 match SPOC's own list (TCE), 92 copies of a stronger signal, 13 new, **0 pass** |
| 6 | Deep tests, information only, on the two signals that failed only the size gate (`scripts/s07_deep_info.py`) | see Leads |

Numbers: `numbers.json` (made by `scripts/analyse.py` from the raw run files in `data/run_*`).

## The 29 unlisted stars

| What TESS shows | Stars |
| --- | --- |
| No dip at Gaia's period, nothing else above cutoff (Gaia candidate not confirmed) | TIC 207399049, 150431271, 38814673, 248569057, 305165733, 307793295, 151360834, 169468881, 651372537, 2001475735 |
| A dip, but at another period with a second eclipse or unequal odd/even dips: two stars eclipsing each other | TIC 279773873 (1.693 d; Gaia's 5.078 d is 3x), 179080553 (3.648 d; Gaia 1.216 d is 1/3), 470993218 (7.060 d), 470888143 (1.845 d), 87433458 (1.616 d), 15442434 (6.637 d), 400170926 (5.896 d, twice the 2.945-d signal SPOC's own pipeline already flagged; Gaia's 0.885 d is not seen) |
| A dip, but the light between dips is not flat or the dip is not seen every year (variable star) | TIC 348869022 (1.233 d), 4638108 (2.208 d, a 7,100 K star), 252932222 (cutout light curve, crowded) |
| A dip at Gaia's period below our search cutoff (too few transits in one TESS sector) | TIC 116851260, 5045757, 435052739 |
| Too little data to tell | TIC 249073816, 248088280 (QLP noise 3,000-12,000 ppm) |
| Never observed by TESS | TIC 180140238, 276856449 |
| Clean giant-sized dip, fails only the size limit (lead) | TIC 93622019, TIC 445886244 |

## Leads (not candidates)

Our cheap gates were built for planets smaller than about 8 Earth radii (gate G3, frozen in
`calibration/periodic_gates_v6.yaml`). A hot Jupiter, or a small star, is bigger than that, so this
search cannot pass one. Two signals failed nothing else:

- **TIC 93622019** (Gaia DR3 5345417757181174144, T = 12.2, a 6,100-6,500 K star). TESS (QLP, 760 days)
  sees a 1.08% dip every **2.1239 d**; Gaia listed 2.8317 d, which is 4/3 of that (Gaia's sparse
  sampling picked an alias). About 14-16 Earth radii (1.2-1.4 Jupiter radii) if it is on this star.
  Deep tests: dip on the target in the pixels, star density from the fit matches the star, the dip
  shape rules out a large eclipsing body, no Gaia companion or eclipsing-binary flag, Gaia classes the
  star's variability as a transit ("EP"). Gaia's star size (1.41) and temperature (6,075 K) differ
  from the TIC's (1.22, 6,502 K).
- **TIC 445886244** (Gaia DR3 1218568950151657216, T = 14.0, a 5,200 K star). No SPOC or QLP light curve;
  our own cutout photometry (4 sectors) shows a 1.3-1.4% dip every **1.4742 d**, Gaia's period.
  About 10-11 Earth radii (1 Jupiter radius). Deep tests: dip on the target in the pixels (no
  neighbour can make it), density matches, no Gaia companion flag, Gaia class "EP". The shape test
  could not rule out a large body (cutout light curve too noisy).

Case pages: `cases/TTC-0023/`, `cases/TTC-0024/`.

Neither is a TOI or CTOI, and an ADS search (27 Nov) found no paper naming either star or Gaia id.
TRICERATOPS (three runs each, `scripts/s08_triceratops.py`): TIC 93622019 FPP 0.022, 0.036, 0.062, NFPP ~0
(mostly 'planet on the target'; above the 0.015 validation bar); TIC 445886244 FPP 0.39, 0.44, 0.55, NFPP 0.12-0.37
(much of it from a neighbour, TIC 445886248, that our own pixel test excludes). LEO-Vetter flags neither. The spread
between runs is large (docs/METHOD_AUDIT.md). All of it is information only: the verdict stays
'fail' on G3. Both are giant-sized, so a low-mass star is as likely as a planet; only radial velocities can
tell. Details: `data/deep_info/` (verdict run `2026-11-27_gaia-dr3-transit-candidates-deep-info_fb7b2c`).

**Update, 28 Nov 2026 (UTC):** the three TIC 93622019 runs above are replaced. They were made before a toolkit bug
was fixed (it left out the background-star scenarios). Re-run through `vetters.triceratops` with the
`deep_tests_v5` settings (final fit, one exposure length, 20 runs): mean FPP 0.025 (range 0.014 to 0.033),
NFPP about 0, still above the 0.015 bar. Raw: `data/deep_info/93622019_triceratops_20runs_2026-11-28.json`.
A first attempt two hours earlier returned *unmeasured* because the Gaia look-up failed
(`data/deep_info/93622019_triceratops_20runs_attempt1_unmeasured.json`); it is kept and not quoted.
TIC 445886244, same settings, on our image-cutout photometry: mean FPP 0.58 (range 0.52 to 0.63), NFPP 0.41
(0.33 to 0.47); its three earlier runs are replaced too. Raw: `data/deep_info/445886244_triceratops_20runs_2026-11-28.json`.

## Side finding about Gaia's periods

For the 185 known hosts, Gaia's period matched a known period (within 0.5%, ratios up to 10) for only
48. Gaia's transit periods are unreliable on their own; anyone using this list should search TESS
over all periods, not only at Gaia's.

## Limits

- The size gate makes this search blind to giant planets by design. A search for giant planets would
  need its own gate set (new calibration version, testing-flow PR).
- 2 stars never observed; 2 too noisy. Cutout photometry is simple (3x3 pixels, no crowding correction).
- No fake planets were planted: this was a check of 29 named stars, not a blind survey.

## How to re-run

```bash
python3 scripts/s01_sample.py && python3 scripts/s02_known.py
cd data && for k in 0 1 2 3; do python3 ../scripts/srch.py $k 4; done          # TESS-SPOC
for k in 0 1 2 3; do python3 ../scripts/srch.py $k 4 --qlp --tics $(cat qlp_tics.txt); done
QLP_FLUX=det_flux python3 ../scripts/srch.py 0 1 --qlp --tics 435052739
python3 ../scripts/triage.py run_spoc; python3 ../scripts/triage.py run_qlp --qlp
QLP_FLUX=det_flux python3 ../scripts/triage.py run_qlp_det_flux --qlp; cd ..
python3 scripts/s04_gaia_period.py; python3 scripts/s05_tesscut.py 252932222 2001475735 445886244
python3 scripts/triage_tesscut.py; python3 scripts/s06_catalogues.py
python3 scripts/s07_deep_info.py 93622019 data/run_qlp; python3 scripts/s07_deep_info.py 445886244 data/run_tesscut
for n in 2 3; do python3 scripts/s08_triceratops.py 93622019 data/run_qlp $n; python3 scripts/s08_triceratops.py 445886244 data/run_tesscut $n; done
python3 scripts/s09_figures.py      # case figures
TT_MODEL=<model id> python3 scripts/record_deep.py
TT_MODEL=<model id> python3 scripts/analyse.py --record
```
Light curves come from the shared cache (`lccache`); nothing bulky is stored here.
TRICERATOPS needed `pytransit` patched locally (numpy 2 removed `numpy.int`; one import line in
`pytransit/orbits/orbits_py.py`) and `leo-vetter` installed; neither is in `requirements.lock`.
