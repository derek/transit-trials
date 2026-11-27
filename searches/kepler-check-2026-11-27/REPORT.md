# Kepler and K2 as a second look at survivors (2026-11-27)

**In plain words.** Kepler (2009-2013) and its second mission K2 (2014-2018) watched a few per cent of the stars TESS
looks at, with pixels five times sharper. Step 7 of the data-sources plan ([docs/DATA_SOURCES.md](../../docs/DATA_SOURCES.md))
adds a check for every survivor they also watched. The toolkit looks for the same dips in the old data and asks
three questions:

- **Same dip, same depth?** (`kepler.transit`) A dip that should be easy to see but is missing, or one much
  shallower in Kepler's sharper pixels, points to a neighbouring star leaking into TESS's big pixels.
- **A second dip half an orbit later?** (`kepler.secondary`) That points to an eclipsing pair of stars.
- **Alternating deep and shallow dips?** (`kepler.odd_even`) Then the real period is twice as long: an eclipsing pair.

It is **information only** (`calibration/kepler_v2.yaml`): it shows on the report but cannot rule anything out.

**Tried on every settled TOI in the Kepler field** from the [vetting-tests answer key](../vetting-tests-2026-11-26/README.md)
(144 TOIs: 112 planets, 32 false positives), using each TOI's own period, time, duration and depth. Kepler or K2 had
usable data for 100 of the planets and 10 of the false positives. Most of the false positives are faint stars
that Kepler never targeted.

| check | planets flagged (of 100 measured) | false positives flagged (of 10, or 7 where a dip was seen) |
| --- | --- | --- |
| same dip, same depth | 2 | 5 |
| second dip | 2 | 3 |
| alternating depths | 5 | 3 |
| **any of the three** | **9** | **8** |

Source: [numbers.md](numbers.md), per-TOI table [data/kepler_field_tois.csv](data/kepler_field_tois.csv).

Each of the 9 flagged real planets has a likely explanation:
- Five belong to systems whose orbits speed up and slow down because of other planets (Kepler-210 b and c,
  Kepler-396 c, Kepler-51 d, Kepler-103 c). That smears a fixed-period average.
- Two were picked up by TESS at twice their true period (Kepler-37 d, Kepler-89 e).
- Two have a TESS depth more than twice Kepler's (Kepler-718 b, Kepler-856 b). Both are faint stars (TESS
  magnitude 14.7 and 15.0), where TESS's correction for light from neighbours is uncertain.

**The first rules were too strict, said openly.** Version 1 (`calibration/kepler_v1.yaml`, kept for the record)
flagged 74 of the 100 real planets ([numbers_v1.md](numbers_v1.md)). Kepler's light curves are so precise that a
1-2% depth difference, which comes from the instrument, already counts as "many sigma". Version 2 adds three
rules, all chosen after seeing that run:

- the depth is read from the middle of the dip, as TESS's fit does;
- a second dip must be at least 5% as deep as the main one (a hot giant planet's own eclipse is real but only about
  1% as deep);
- odd and even dips must differ by more than 10%.

With version 2 the check flags 9 of the 100 real planets and still flags 8 of the 10 false positives. That is the
same sample the rules were chosen on, so these numbers are optimistic. That is one reason the check stays
information only.

**Cost and limits.**
- One cached MAST query per survivor finds whether Kepler or K2 watched it (both missions are over, so the answer
  is kept forever). Light curves (about 1 MB per Kepler star) are downloaded only for stars it did watch.
- Only the official long-cadence (30-minute) light curves are used. K2's are noisier than Kepler's.
- The TESS period is allowed to drift by up to 0.2% over the years in between. Planets whose timing wobbles more
  than that (strong transit-timing variations) can look odd.
- Single dips are not checked yet.

**Records.** Every result is in the shared verdicts table (sample `kepler-check-2026-11-27`, `data_kind`
control, outcome `info`).

**Re-run:** `python3 searches/kepler-check-2026-11-27/scripts/validate.py [--record]`.

AI assistance: designed, run and written by Claude (claude-opus-5-5) under Derek's direction.
