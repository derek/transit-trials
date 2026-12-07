# Grading plan: NASA 2-minute and QLP light curves (DIPLO release "Cadence"; this set calls it 0.13) on fresh blind set B

Written 6 Dec 2026, before any run of this item on the set. The set's documents call this item "0.13" (the roadmap
has since dropped numbers; it will ship under the next free version with code name Cadence). The scorer's release
key stays `0.13`. This is the last planned grade on set B: after it the set is spent and per-star files may be opened.

**Item under test:** each sector of a star's light curve is read from the TESS-SPOC full-frame curve when there is one,
else NASA's SPOC 2-minute curve (averaged into bins as long as that sector's full-frame exposure), else MIT's QLP curve
(`calibration/lightcurve_sources_v1.yaml`, configs `quick@11` / `full@11`, diplo branch `claude/project-thread-euhz2q`).
**Comparison line:** `quick@10` from the same DIPLO commit (TESS-SPOC only, with the light curve built from the TESS
images when NASA has none, release "Mosaic"). The two configs differ only in the `sources` file, so the pairing is
strict: same code, same data cache, same cutoffs, only which light curves are read differs. Config numbers may be
renumbered when the branch is rebased; the comparison stays "the config with lightcurve_sources_v1 vs the same config
without it".

**Why this set can see it.** The `other_lc` stratum (15 confirmed planets, 25 confirmed false positives) are stars with
fewer than two TESS-SPOC full-frame sectors; most of their data is 2-minute or QLP. The tag `has_2min` crosses strata.
Stars whose every observed sector has a TESS-SPOC curve read exactly the same light curve under both lines (pinned by
diplo `tests/test_cadence.py`), so they must give exactly the same call.

## What is run

- **Headline mode `search`** (this change moves what the search sees, so GRADING.md requires it). DIPLO's periodic
  search runs on each star, real and upside-down, with the star's own null cutoffs (`pipeline.null_cutoffs`), as
  `diplo TIC...` does. Cheap gates `periodic_gates_v10` as shipped in the config, `G0_stat` included (the signal must
  be above the star's chance level); only `G0b_known` and `G0b_tce` are left out (every star is a TOI). Every candidate
  (`pipeline.candidate_rows`) within 1% of the TOI period gets the deep tests (`deep_tests_v14`, no TRICERATOPS) if it
  passes every cheap gate. **Call:** `kept` if such a candidate passes the deep tests; `kept` with first_failed_gate
  `period_x2` / `period_half` if only a candidate at twice / half the period does; `ruled_out` with the first failed
  gate or test of the best-matching candidate; `ruled_out` / `missed_period` if no candidate is near the TOI period
  (other kept signals listed in notes); `not_settled` for anything unmeasured, a crash, an outage, a timeout, or a TOI
  period outside the search's own range (`outside_search_range`). "Kept" means "survives the cheap gates and the deep
  tests without TRICERATOPS", not Vetted.
- **Secondary mode `given`** (reported, never used to rescue a missed mark): the TOI period and duration go to
  `vet.measure` (`mode: given`), gates as the 0.11 plan (G0_stat, G0b_known, G0b_tce, G1_mirror left out), deep tests
  as above.
- **Shortcut, declared now:** where the two lines load bit-identical light-curve arrays (checked per star and saved as
  `identical_input`), the star is run once and the result is written for both lines: same code, same input, same
  cutoffs give the same result. Every other star is run twice.
- `lc_source` column: the sources the after line read (`tess-spoc`, `spoc2min`, `qlp`, `diplo-pixels`, joined by `+`),
  with the per-sector map in the raw file; the before line's source is in the raw file too.
- Data: the run's own download folder, shared by both lines; on an archive outage each file is tried on its mirrors
  (MAST, MAST download API, AWS copy for TESS-SPOC and QLP); if all fail the star is `not_settled` and the copy tried
  is named.
- Runs in Transit Trials GitHub Actions (`.github/workflows/blind-b-cadence.yml`), 8 shards, from `data/sample.csv`
  only (no strata, tags or labels).

## Pass marks

1. **Headline:** `other_lc` planets kept in `search` mode goes up (after minus before at least +1, paired; exact sign
   test reported either way), and `other_lc` stars `not_settled` goes down. A sign-test p under 0.05 is needed before
   the release notes may say the gain is more than chance; otherwise they say "a small gain on 15 planets".
2. **False positives:** `other_lc` false positives kept rise by at most 3 (about the 95% range on 25 stars), over the
   whole set by at most 4. Reported with Wilson ranges before and after.
3. **No leak:** every star whose after line read only TESS-SPOC curves has `identical_input` true and the same call on
   both lines. One exception stops the grade as "not clean".
4. **No loss elsewhere:** stars outside `other_lc` lose no kept planet (kept before, not kept after). Any loss is counted
   (by number only) and makes the release "not as intended" on that mark; the coordinator then decides under the
   ship-if-net-better rule, with a deeper look queued.
5. **No false positive reaches Strong candidate:** TRICERATOPS (repeated runs, mean and range, with the line "assumes the
   dip is real and a typical target") on every star kept after whose call changed, checked once the calls are in.
6. **Everything reported:** all four strata and the tags, both classes, both modes, not-settled counts, Wilson 95%
   ranges, flips both ways, the sources read, and the spread between lines next to the statistical error.

If mark 1 fails the change is reported as "no measurable gain on this set" (it still turns "not measured" stars into
measured ones, which is reported as its own count). If mark 2, 3 or 5 fails, the release is held and Derek decides.
Nothing here edits a shipped or registered file: a problem this grade shows is fixed on other stars, and this set
cannot grade that fix.
