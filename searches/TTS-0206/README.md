# TTS-0206: Hunch test H-0179: were the 11 never-observed leftover stars unusual?

**Result:** The hunch held up, but the test says little. None of the 753 other stars in the sample is missing from
TESS's sky coverage (0 of 753, 95% range 0-0.5%), against 11 of the 30 leftovers in [TTS-0179](../TTS-0179/)
(37%, 95% range 22-55%). That gap was almost guaranteed: a star needs at least one TESS sector before NASA or MIT can
make a light curve for it, so the other 753 stars could only have had sectors. No planet candidate; this run searched
no light curves.

**In plain words:** Gaia's DR3 catalogue lists 783 stars that wobble as if pulled by an unseen companion under 80
Jupiter masses (a brown dwarf or giant planet). Three hunts looked for those companions passing in front of their
stars in TESS data: [TTS-0042](../TTS-0042/) with NASA's TESS-SPOC light curves (512 stars), [TTS-0155](../TTS-0155/)
with MIT's QLP light curves (241 more) and TTS-0179 with our own light curves from TESS's full-frame pictures (the last
30). TTS-0179 found that 11 of the last 30 were never inside any patch of sky TESS has watched (a "sector") and guessed
that this, not a weak pipeline, is why they had no light curve. This run counted the sectors for every star.

## The test, as written before it ran (ledger line H-0179, added 5 Dec 2026)

- HUNCH: 11 of the 30 leftover stars were never in any TESS sector, so no better light-curve source could have rescued them.
- TEST: count `sectors_observed` for the other measured stars (`data/sectors.json` in TTS-0179 has its 30).
- HELD UP IF: the never-observed share among the others is clearly below 11/30 (95% range about 22-55%).

The lead said "the 482 other measured stars"; that was a miscount (TTS-0179's README added 241 + 241). The other
measured stars are 512 (TTS-0042) + 241 (TTS-0155) = **753**, and all of them were counted. The rule itself was not changed.

## What was done

| | |
|---|---|
| Sample | All 783 stars of TTS-0042 (`searches/TTS-0042/data/coverage.csv`), grouped by which hunt measured them: TTS-0042 512, TTS-0155 241 (rows without `error` in `searches/TTS-0155/data/search.jsonl.gz`), TTS-0179 30 (rows with `error`) |
| Data | TESS full-frame sector list per star from MAST's TESScut sector service through the shared cache (`lccache.sectors_observed`, cached lists up to 30 days old are reused). Positions from the sample's Gaia DR3 coordinates, so no TIC catalogue call was needed (`scripts/s01_sectors.py`). All 783 lists read, no errors. No archive was down |
| Count | `scripts/s02_count.py`, 95% ranges by the Wilson method; output `numbers.json`, per-star lists `data/sectors_all.json` |
| Check | The 30 leftover stars' sector lists match TTS-0179's own `data/sectors.json` exactly (30 of 30) |

## Hunch follow-up

**H-0179 (from TTS-0179): held up.** Numbers from `numbers.json`:

| Group | Stars | Never in a TESS sector | 95% range | Median sectors (if observed) | 1-2 sectors only |
|---|---|---|---|---|---|
| TTS-0042 (NASA TESS-SPOC light curve) | 512 | 0 | 0-0.7% | 6 | 61 |
| TTS-0155 (MIT QLP light curve) | 241 | 0 | 0-1.6% | 7 | 24 |
| Both (the "others") | 753 | **0** | **0-0.5%** | 6 | 85 |
| TTS-0179 leftovers | 30 | **11** | **22-55%** | 3 (19 observed stars) | 6 |

The never-observed share among the other 753 is far below 11 of 30, which is what the lead asked for. But this was
close to certain before the count: NASA's and MIT's light curves are cut from the same sectors, so any star with one
of them is in at least one sector. The count does confirm the hunch's main point: all 11 never-observed stars in the
whole sample of 783 (1.4%) are among the leftovers, so no other light-curve source (TESS-SPOC, QLP or full-frame
pictures) could have covered them. The 19 leftovers that TESS did observe had fewer sectors (median 3 against 6),
which fits the other half of TTS-0179's guess (too faint or too briefly watched for the standard pipelines) but was
not part of this test.

## Hunch

Hunch: none this run.

## Suggested test improvements

None.
