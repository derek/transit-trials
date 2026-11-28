# Process notes: exocomet and crumbling-planet searches (26 Nov 2026)

Every step, every cutoff and every change made during the run, for the process guide. Model: `claude-opus-5-5`.

## Steps as run

1. **Literature first (ADS, 26 Nov).** Norazman et al. 2025 (MNRAS 542, 1486) searched TESS sectors 1-26 for asymmetric single dips (found Beta Pic plus TIC 280832588, 73149665, 143152957, 229790952, 110969638). Others: Zieba 2019 and Pavlenko 2022 (Beta Pic), Gibson 2025 (RZ Psc), Kennedy 2019 and Dumond 2025 (Kepler), Hon 2025 (BD+05 4868 Ab, TIC 466376085). None of the six Norazman stars or RZ Psc are in our A/F sample (they are fainter than T = 8), so the exocomet novelty space was sectors 27+ on bright nearby A/F stars.
2. **Samples (disjoint from earlier runs).** Exocomets: TIC dwarfs, Teff 6500-10500 K, T 5-8, d < 150 pc (8,371; MAST TIC query). First planned T 5-9 (12,351), cut to T < 8 because fetching was CPU-bound (FITS parsing, ~1.5-2 s per star with 4 cores). Crumbling planets: planet run 3's K dwarfs with T < 11 (1,795; first planned T < 11.5, cut for the same reason). Run 3's periodic search had a consistency gate and odd/even test that throw out variable-depth signals, and searched only P > 0.5 d.
3. **Data.** `lccache` TESS-SPOC FFI light curves only (no new downloader). 571 A/F stars have no TESS-SPOC light curve (recorded unmeasured). No archive outages.
4. **Exocomet detector** (`scripts/exolib.py`, `search_E.py`). Per sector: QUALITY = 0, 30-min bins, iterative sinusoid prewhitening (up to 12 frequencies, 0.5-23 c/d, stop when peak < 4x median amplitude), 3-d running median with dips clipped in the second pass, upward 5-sigma single bins removed (flares), then a bank of 12 comet templates (linear ingress 0.021/0.06/0.15 d, exponential egress 0.08/0.16/0.32/0.64 d). SES = amplitude / robust scatter of all amplitudes in that sector (red noise included).
5. **Exocomet gates** (`tools/cometgates.py`, `calibration/exocomet_gates_v1.yaml`), fail-closed: C1 common mode (other sample stars on the same sector and camera dipping within 0.5 d; Poisson p >= 0.01), C2 coverage, C3 edge/gap distance, C4 momentum dump within 0.25 d of the start and <= 10% flagged cadences, C5 background shift, C6 centroid shift (both in units of the scatter of dip-length averages), C7 dip in raw SAP flux (crowding-corrected), C8 no flare within 1 d, P1 depth <= 5%, S1 comet beats its own time-reverse by dchi2 >= 9, R1 at most one other similar dip on the star.
6. **Crumbling-planet detector** (`search_D.py`). Per sector: 30-min bins, 0.5-d running median, astropy BLS (objective SNR) on a log grid 0.33-3 d (drift < 0.015 d per sector), score S(f) = sum of per-sector SNR^2 (semi-coherent). Five peaks per star (masking 1% around found periods and their 1/2, 2, 1/3, 3 multiples), each refined coherently over all sectors and measured: per-transit and per-sector depths, secondary, odd/even (info only), tail after egress, out-of-transit flatness.
7. **Crumbling gates** (`calibration/crumbling_gates_v1.yaml`): G0 dip/bump ratio > upside-down null max, G0b not TOI/CTOI/TCE (n/m <= 10, 0.3%, via `tools/gates.period_match`, lists fetched 26 Nov 02:34 UTC), G1 secondary < 3 sigma, G1 out-of-transit chi2/dof < 10 (looser than the planet runs' 3: crumbling planets have forward-scattering bumps; BD+05 4868 Ab gives 4.8), G1 no single transit >= 30% of the SNR^2, G2 >= 3 transits, G3 depth <= 3%, G4 duration 0.25-3x expected for the star. Class "variable" if transit or sector depth chi2/dof > 3 or a tail > 3 sigma.
8. **Nulls**: identical searches on upside-down light curves (flux -> 2 - flux), same clipping after the flip. Cutoffs: exocomet SES 52.1 (null max after all gates, TIC 231061242), crumbling ratio 4.33 (null max, TIC 240181989; second 2.14).
9. **Injections**: 400 comet dips (depth 0.01-1% log-uniform, ingress 0.02-0.15 d, egress 0.08-0.6 d, start times with data around them) and 200 crumbling transits (P 0.35-2.4 d, mean depth 0.05-1%, per-transit scatter 30-100% of the mean, tail 0-2x duration) multiplied into real light curves, then the full search + gates.
10. **Verdicts**: six runs in the shared table (real / inverted / injected for each search), model id in `code_version`.

## Changes made during the run (and why)

- **Exocomet C4 changed before the real sample was looked at.** The first version (no flagged cadence at all inside the dip) killed the known Beta Pic comet dip (7 flagged 2-min cadences inside a 2-day dip). Now: no momentum dump within 0.25 d of the dip's start, <= 10% flagged cadences.
- **Exocomet "comet beats a symmetric dip" test dropped as a gate** (kept as a number): the Beta Pic dip fits a symmetric Gaussian better (dchi2 -170) while beating its time-reverse by 240.
- **R1 (repeating dips) added after the first real + null pass**: an eclipsing A star (AF Dra, HIP 101260) passed every other gate. Applied identically to the null, which lowered the null max from 100.6 (a strongly variable star) to 52.1.
- **A flare-shape test was tried and dropped**: the share of the dip in its deepest bin did not separate flipped flares from comets cleanly (0.23-0.61 for flare-like null events). The null maximum is therefore set by a flipped flare and kept as the frozen cutoff.
- **Crumbling null fixed before any cutoff was set.** First pass: null ratios up to 5,000,000. Three causes, each fixed identically in the real and null runs: (a) the plain MAD of the residuals was 0 on smoothly varying stars (a running median returns the central value on monotonic stretches), giving infinite SNR; scatter is now the larger of MAD and point-to-point MAD / sqrt 2, and a sector with zero scatter is skipped; (b) flares turn into perfect dips when flipped; flares are now found in the original orientation (brightenings > 4 sigma, plus 1 bin before and 3 after) and masked in both runs; (c) sectors whose PDCSAP flux jumps by > 20% (broken pipeline segments, e.g. TIC 349917500 sector 79 at 0.49 and 2.56 times the median) are skipped; isolated single-bin outliers > 10 sigma are removed in both directions.
- **G1 single-event gate added after the first real pass**: all 13 stars that passed the other gates were one deep event (often an eclipse) folded in at many trial periods (single-transit share 0.86 to 216). This is the planet runs' existing "no single event > 30%" rule, forgotten in v1's draft. BD+05 4868 Ab gives 0.11.
- **Injection start times** first fell into data gaps; regenerated so each start has data within every 0.25 d of +-1 d.

## Lessons for the process guide

1. **Flipped flares are comets.** Upside down, a flare's sudden rise and slow decay is the exact comet template. A comet search's null maximum will be set by flares unless the flare test is orientation-free. Here it raised the cutoff from about 28 to 52.
2. **Pulsating A/F stars need pulsations fitted together with the dip.** Prewhitening first leaves enough red noise that a 0.5% comet dip on a quiet A star scores about 30, and Beta Pic's comet scores 11. Completeness at the frozen cutoff was 0 of 400.
3. **A semi-coherent "sum over sectors" score needs a robust noise floor.** One zero-scatter sector or one broken sector can give a single star an infinite score and wreck a ratio-based null.
4. **Mask flares in both runs, found in the original orientation**, for any dip search on active stars (K/M dwarfs).
5. **Keep the "no single event dominates" gate in every periodic search**, including ones that are meant to allow variable depths.
6. **Known answers outside the sample are still worth running**: Beta Pic (too bright for the sample) caught a gate that would have killed its own comet.
7. CPU, not network, limits `lccache` bulk fetching on a 4-core machine (~1.5-2 s per star with many sectors).

## Limits

- Exocomet search: negative result says little about Beta Pic-like comets (0.01-0.3% deep). It rules out only very deep (~1%) comet dips on quiet stars, and even those only partly.
- Crumbling search: steady dips shallower than about 0.07% are missed (none of 7 known TOIs at 200-730 ppm in the sample cleared the bar); deep injected crumbling planets (0.5-1%) are lost 42% of the time, mostly to the out-of-transit flatness gate.
- Pixel-level and faint-neighbour tests were not needed: nothing survived the light-curve gates.
- SIMBAD was unreachable (HTML error page); novelty checks used TOI/CTOI/TCE and VSX only.
- The shared toolkit (`tools/transit`) merged while this ran; this search uses `lccache` and `verdicts` directly and its own dip-shape detector (specific to this search). Porting the flare mask and robust noise floor into the toolkit's single-dip module is a follow-up.

## Re-running

Scripts expect a working folder with the target lists (`data/targets_*.csv`) and write their jsonl outputs there (paths inside are `/home/user/work/exo`; change `sys.path` lines to `tools/`). Order: `fetch.py` -> `search_E.py targets_E.csv E_real.jsonl 1` / `-1` -> `triage_E.py` -> `gen_inj.py E` -> `search_E.py ... inj_E.csv` -> `eval_inj_E.py`; same for `_D`. `headline.py` recomputes every number. Raw jsonl outputs (~14 MB) are not committed. Beta Pic known answer: `LCSRC=spoc2min search_E.py bpic.csv ...` with TIC 270577175.
