# Gaia DR4 release day: names, star look-ups and mirrors

Written 28 Nov 2026, before Gaia DR4 comes out on 2 Dec 2026 (searches auto-start 2 Dec
12:00 UTC). Three things have to be settled before then: the names our tests are recorded under,
how we find a star's DR4 entry, and which servers we ask for the data, in which order.

**In short:** the 24 Gaia light-curve gates, the independent-data check GA8, the pre-registered
test N6 and a DR4 match note are now in the verdicts test list. A star's DR4 entry must be found
through DR4's `dr3_neighbourhood` table, never by reusing the DR3 number; `lc.gaia_dr4_for_tic(tic)`
does that (added 28 Nov, tests in `tests/test_gaia_dr4_lookup.py`). On release day the
script `discovery-gaia-dr4/scripts/mirror_probe.py` (project folder) is run first and says which
servers already carry DR4; on 28 Nov none did.

## 1. Test names in the verdicts table

Added to `tools/verdicts/tests.csv` and the shared copy `shared-data/verdicts/tests.csv` on
28 Nov 2026. The repository copy had fallen four rows behind the shared one
(`spectrum.double_lined`, `spectrum.third_lines`, `null.prereg`, `stellar.phase_coherence`);
those were copied over in the same change, so the two lists are identical again (144 names).

| Gate in `gaia_gates.py` | Test name | Cutoff |
|---|---|---|
| GA0 S/N above the upside-down run's maximum | `gaia_lc.ga0_snr` | re-derived every run |
| GA0 at least 3 dip events | `gaia_lc.ga0_events` | >= 3 |
| GA0 at least 4 snapshots in dips | `gaia_lc.ga0_points` | >= 4 |
| GA0b not in DR4's own transit list | `gaia_lc.ga0b_dr4_transit_list` | not listed |
| GA0b not a catalogued eclipsing binary | `gaia_lc.ga0b_eb_catalogue` | not listed |
| GA0b no TOI / CTOI / known planet at the period | `gaia_lc.ga0b_known_planet` | no match (0.3%) |
| GA0b no NASA detection report at the period | `gaia_lc.ga0b_spoc_tce` | no match (0.3%) |
| GA0b no known variable within 5" | `gaia_lc.ga0b_vsx` | none |
| GA1 survives dropping any one event | `gaia_lc.ga1_leave_one_out` | > 0.6 x cutoff |
| GA1 no event carries half the signal | `gaia_lc.ga1_max_event` | < 0.5 |
| GA1 both halves of the 5.5 years show it | `gaia_lc.ga1_halves` | S/N > 2 each |
| GA2 odd and even dips agree | `gaia_lc.ga2_odd_even` | < 3 sigma |
| GA2 no dip half an orbit later | `gaia_lc.ga2_secondary` | < 3 sigma |
| GA3 not one of Gaia's scanning rhythms | `gaia_lc.ga3_scan_period` | not within 0.5% |
| GA3 flat outside the dips | `gaia_lc.ga3_oot_chi2` | < 3 |
| GA3b no known asteroid passing | `gaia_lc.ga3b_asteroid` | none (service down = unmeasured) |
| GA4 dip in at least 7 of 9 detector strips | `gaia_lc.ga4_ccd_count` | >= 7 |
| GA4 no strip carries 40% of the dip | `gaia_lc.ga4_ccd_max` | < 0.4 |
| GA5 same depth in blue and red light | `gaia_lc.ga5_colour` | < 3 sigma |
| GA6 planet-sized | `gaia_lc.ga6_radius` | < 2.2 Jupiter radii |
| GA6 dip length fits the star | `gaia_lc.ga6_duration` | 0.25-2 x expected |
| GA7 no neighbour within 3" that could make the dip | `gaia_lc.ga7_neighbour` | none |
| GA7 RUWE | `gaia_lc.ga7_ruwe` | < 1.4 |
| GA7 double-image fraction | `gaia_lc.ga7_ipd_multi` | < 10 |
| GA8 dip seen in TESS or ZTF at a Gaia-allowed period | `gaia_lc.ga8_independent` | seen |
| N6 (pre-registered) target dims when Gaia looked mid-transit | `gaia.dr4_in_transit` | frozen in `discovery-vetting-tests/prereg/02_new_tests.yaml` |
| How the DR4 source was found (section 2) | `gaia.dr4_id_match` | info |

`gaia_gates.py` now carries the same mapping (`GATE_TESTS`, `GA8_TEST`, `N6_TEST`), and its
self-test fails if a gate has no name or a name is missing from the shared list. One recording
rule follows from the verdicts rules: `gaia_gates.evaluate()` fails a gate whose input is
missing (fail-closed), but the row for that gate is written as `unmeasured`, not `fail`. It still
stops the candidate.

## 2. Finding a star's Gaia DR4 entry

### What DR4 says about its numbers

From the DR4 draft data model (pre-released June 2026, section 7.3 `dr3_neighbourhood`,
pages 567-570; copy in the project folder `discovery-gaia-dr4/dl/`) and the ESA DR4 content page
(cosmos.esa.int/web/gaia/dr4, read 28 Nov 2026):

- "Users wishing to look up the DR4 record for an astrophysical source identified in E/DR3 must
  not simply extract the record from DR4 having the same source identifier." Most stars keep
  their number, but sources were merged, split and deleted during DR4 processing, so some get a
  new number and some old numbers point at a different star or at nothing.
- `dr3_neighbourhood` (2,448,832,159 rows, 29 GB) lists, for each DR4 source, the DR3 sources
  near it: `source_id` (DR4), `dr3_source_id`, `angular_distance` (mas, DR4 position carried
  back to 2016.0 with DR4 proper motion), `magnitude_difference` (G, DR4 minus DR3),
  `proper_motion_propagation`, and `probable_match`. A DR4 source can have none, one or (rarely)
  several DR3 counterparts. It is built from a 2" search.
- `probable_match` is true when the separation is under 60 mas and -0.25 <= G(DR4) - G(DR3) <=
  0.35 (lopsided because the G band was recalibrated).
- DR4's reference epoch is J2017.5 (DR3: J2016.0; the TIC: J2000).
- DR4's `gaia_source` holds only a high-quality subset (about 2 of 2.8 billion sources). The
  rest appear only in `all_source_astrometry`, `all_source_photometry`, `all_source_rvs` and
  `all_source_flags`. A star missing from `gaia_source` is not necessarily missing from DR4,
  and its epoch light curve may still exist.
- DR4 also ships `tmass_psc_xsc_best_neighbour`, a direct link from 2MASS (which the TIC is
  built on) to DR4: a second, independent route.

### Our stars today

All 25 case stars were run through `lc.gaia_for_tic` on 28 Nov: 17 have the same number in
DR2 and DR3, 8 were found through DR3's `dr2_neighbourhood`, and one of those 8, TTC-0012
(TIC 193980106), has a different DR3 number from its DR2 one (2083119719080106496 ->
2083119714778755840). That is the trap the AGENTS.md rule is about, and DR4 can set the same
trap for other stars.

### How `lc.gaia_dr4_for_tic` works

A function next to `gaia_for_tic` (in `tools/lccache.py`), which keeps returning DR3 unchanged. Steps:

1. Start from the DR3 row: `gaia_for_tic(tic)` (already handles the DR2 numbers in the TIC).
   Keep its `_match`.
2. Look the DR3 number up in `gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN (...)`
   (batched, cached per star like the DR3 look-ups, in a separate cache folder).
3. Keep rows with `probable_match = true`. Exactly one: that is the DR4 source,
   `_dr4_match = 'dr3_neighbourhood'`.
4. Several probable rows (the DR3 source was split): return the one with the smallest
   separation, then smallest |magnitude difference|, but flag `_dr4_match = 'ambiguous'` and
   `_dr4_n_candidates`. Its verdict row (`gaia.dr4_id_match`) is `unmeasured`, so no DR4-based
   test on that star can count as a pass until someone has looked. A split matters for us: the
   TESS dip may belong to either of the two new sources.
5. No probable row, or the DR3 number is absent: fall back to a position search in DR4
   (`gaia_source` and then `all_source_astrometry`) around the DR3 position carried to J2017.5
   with the DR3 proper motion, radius 1", ranked by separation then by the G difference;
   `_dr4_match = 'position'`, with the separation and number of candidates. Then check the TIC's
   2MASS id against `tmass_psc_xsc_best_neighbour`; if the two routes disagree, flag `ambiguous`.
6. Nothing found: `_dr4_match = 'none'` and raise `KeyError` (or return a flagged row with
   `missing='flag'`), never empty values that a later test could read as a pass.
7. Return which table the row came from (`_dr4_table = 'gaia_source' | 'all_source_astrometry'`),
   since the second has no combined parameters.
8. Never use the DR3 number as a DR4 number on its own, not even as a last resort; if the same
   number exists in DR4, it is accepted only when `dr3_neighbourhood` says so.

### Its tests (`tests/test_gaia_dr4_lookup.py`; each check was broken once on purpose and the test went red)

Using a fake TAP answer (no network), in `tests/`:

- DR3 number X, DR4 has a different star under X and the real counterpart under Y
  (`probable_match` true): the function returns Y. Go-red: a version that looks up X directly
  returns the wrong star and fails the test.
- Split source (two probable rows): returns `ambiguous`, never a clean match.
- Only a row with `probable_match = false` (G off by 0.5 mag): goes to the position step, never
  accepted from the table.
- Star only in `all_source_astrometry`: found, with `_dr4_table` saying so.
- An HTML page or an outage from the server: `FetchError` (record unmeasured), never "no match".
- The 2MASS route names a different DR4 source: `ambiguous`. The 2MASS look-up fails: `unmeasured`, never "agrees".
- Nothing found: `KeyError`, or a row flagged `none` with `missing='flag'`; a `none` is looked up again next time rather than cached.
- Still to do on release day, once DR4 is live: all 25 case stars must resolve; list how many
  are `ambiguous` or `position`.

This changes `tools/lccache.py` data handling, so it is a testing-flow PR: deep scorecard before
opening it (AGENTS.md). Nothing that the scorecard measures calls it today, so the table should
come out unchanged.

## 3. Where to get DR4, and in what order

ESA says the Gaia ESA Archive is the main access point and that the data, "or a subset
thereof", will also be served by partner data centres: CDS, ASDC, ARI, AIP and Flatiron.
Checked from a cloud session on 28 Nov 2026 15:08 UTC with `mirror_probe.py`:

| Server | Today | Use on release day for |
|---|---|---|
| ARI Heidelberg TAP (gaia.ari.uni-heidelberg.de/tap) | up, DR1-DR3 + FPR, no `gaiadr4` yet; no epoch light curves for DR3 | 1st for source tables. It is what `lccache` already uses (`GAIA_TAP`) and it stayed up in Nov 2026 while the ESA archive did not. |
| ESA Gaia Archive TAP (gea.esac.esa.int/tap-server) | every address returns the same HTML placeholder page | 2nd for source tables (it will be the first to have everything, but expect overload on day 1) |
| AIP Potsdam TAP (gaia.aip.de/tap) | up, DR1-DR3 incl. `gaiadr3.epoch_photometry` | 3rd for source tables; possibly a light-curve route if it adds `gaiadr4.epoch_photometry`. Answers VOTable only, so `lccache._tap_csv` needs a VOTable path before it can be a fallback. |
| CDS VizieR (vizier.cds.unistra.fr; Harvard copy vizier.cfa.harvard.edu) | CDS returns 404s, Harvard copy works; no DR4 catalogue yet (DR3 is I/355, the DR4 number is not known) | position look-ups only, Harvard copy first |
| ESA DataLink (gea.esac.esa.int/data-server) | placeholder | 1st for epoch light curves (`EPOCH_PHOTOMETRY`, `EPOCH_PHOTOMETRY_CCD` for GA4) |
| ESA bulk files (cdn.gea.esac.esa.int, prefix `Gaia/gdr4/`) | listing works, folder empty | 2nd for light curves, in sky-pixel files as for DR3; to local disk only (DR4 FoV light curves are 7.2 TB, per-CCD 23 TB) |
| ASDC, Flatiron | not checked (addresses not published yet) | look on release day |

Rules on the day:
- Run `python3 discovery-gaia-dr4/scripts/mirror_probe.py` first. It writes
  `discovery-gaia-dr4/mirror_status.json` with the time and the order to use. A server counts
  as live only if it lists both `gaiadr4.gaia_source` and `gaiadr4.dr3_neighbourhood` and
  answers a one-row query. A timeout or an HTML page is "not live". Checked on DR3 the same way
  on 28 Nov: ARI and AIP pass, the ESA placeholder fails.
- Record in each run's `provenance.json` which server answered. Different mirrors should carry
  identical tables, but a partner may lag or carry a subset.
- A server that does not answer makes the affected tests `unmeasured`, never a pass, and the
  probe is re-run before switching.
- A new web host used by `tools/` (AIP, the DR4 bulk folder) needs an entry in
  `site/content/sources.yaml` in the same PR.
