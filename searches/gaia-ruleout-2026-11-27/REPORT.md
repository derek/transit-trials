# Gaia tests that can rule a candidate out (2026-11-27)

**In plain words.** Gaia measured most stars TESS looks at. Since PR #57 the toolkit shows several Gaia warnings for
every candidate that survives the cheap tests, but only as information. Derek chose (27 Nov 2026) to let the
well-tested ones **rule a candidate out**, but never hold one back: a star Gaia has no data for (most stars, for the
speed and orbit numbers) is simply *not measured* and the candidate carries on as before.

Three warnings can now rule a candidate out (`calibration/deep_tests_v4.yaml`, `rule_out_tests`):

| Test | Rules out when | Settled TOIs, held-out half: planets lost | false positives caught |
| --- | --- | --- | --- |
| `gaia.eb_neighbour` | a star within 2 arcmin is in Gaia's eclipsing-binary list at the same period and is bright enough to make the dip | 0 of 623 | 62 of 502 |
| `gaia.rv_epoch_scatter` | Gaia's speed measurements scatter by more than 8.4 km/s | 8 of 484 (1.7%) | 96 of 380 |
| `gaia.companion` | Gaia measured an orbit **at the transit period** and the companion weighs more than 13 Jupiter masses even at its lightest | 0 of 670 | 28 of 719 (10 not caught by the speed-scatter test) |

The first two were validated in [searches/vetting-tests-2026-11-26](../vetting-tests-2026-11-26/README.md). The
third is scored here, on the same answer key (1,431 confirmed or known planets and 1,420 false positives, split in
half by star) and with the same code the toolkit runs. Numbers: [numbers.md](numbers.md); per-TOI table:
[data/nss_period_match.csv](data/nss_period_match.csv).

**What the orbit test sees.** When a star is orbited by something heavy, Gaia sees the star's speed swing back and
forth. If that swing repeats at the same period as the dips, the dips come from the thing pulling the star. The size
of the swing gives the companion's weight. Of the 73 answer-key TOIs whose star has a Gaia orbit at the transit
period, 69 are false positives. The other four are labelled "planet" in NASA's list: three are brown dwarfs
(TOI-148.01, TOI-503.01, TOI-5882.01, all far above 13 Jupiter masses), so ruling them out as planets is correct;
the fourth is WASP-18 b (below).

**A change made after looking, said openly.** The first scoring ruled out on any orbit at the transit period. On the
held-out half it lost one real planet: WASP-18 b (TOI-185.01), a giant of about 10 Jupiter masses so heavy that Gaia
measured its pull. We then added the 13 Jupiter-mass limit, the standard line between planets and brown dwarfs. It
is a physical boundary rather than a tuned number, but it was added after seeing the held-out result, so the
held-out half is no longer fully untouched for this one test. Cost: three held-out false positives are no longer
caught (orbits with a light or unknown-mass companion).

**Limits.**
- Gaia published orbits only for stars brighter than about G = 13 to 15 and for periods from about a day to a few
  years, so most candidates are *not measured*, which changes nothing.
- The star's mass comes from our own measurement (`transit/star.py`), else the TIC; with neither, the test can't
  rule out.
- Still information only: RUWE and image shape (they lose 2-4% of planets), the target itself in Gaia's
  eclipsing-binary list (never seen on a TOI, so untested), Gaia's variability class, the Hipparcos-Gaia motion
  test and the star-size second opinions.

**Records.** Every answer-key result is in the shared verdicts table (sample `gaia-ruleout-2026-11-27`,
`data_kind` control). A first recording under the rule without the mass limit was marked superseded.

**Re-run:** `python3 searches/gaia-ruleout-2026-11-27/scripts/validate.py [--record]` (needs the project folder
`discovery-vetting-tests/data/`; the Gaia orbit look-ups are cached in the shared data cache).

AI assistance: designed, run and written by Claude (claude-opus-5-5) under Derek's direction.
