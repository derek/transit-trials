# TTS-0153: Self-lensing flashes from dark partners in Gaia DR4 binaries (slice 1)

**Result: no self-lensing flash found in 250 stars, and none was expected.** Gaia DR4's orbit tilts are precise
enough (median error 0.55 degrees) to say how many of these stars are lined up well enough to flash at all: about
12 flashes should fall inside the TESS data, but almost all on stars where the flash would be far too faint
(0.03-0.05%) for TESS to see. The expected number of detections was about 0.05, so this is a clean negative and
not a strong limit.

## The idea in plain words
When a white dwarf (a dead star about the size of Earth but with most of the Sun's mass) passes in front of its
partner star, its gravity bends the partner's light like a lens. Instead of a dip, the star gets slightly
*brighter* for a few hours, once every orbit. NASA's Kepler found a few such systems (KOI-3278, Kawahara et al.
2018). This search turns our dip finder upside down to look for such brightenings. It repeats the method of
[TTS-0067](../TTS-0067/README.md) (28 Nov, Gaia DR3) on Gaia DR4's much larger orbit list (ledger Gaia line B8).

## Sample (scripts/sel1.py, match.py, ticq.py, sel2.py; Gaia files read 2 Dec 2026 ~19:50 UTC)
- Gaia DR4 `nss_two_body_orbit`, read in full from ESA's bulk Parquet files
  (https://cdn.gea.esac.esa.int/Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit/, 1,788 files, 2.5 GB, ~40 s with 16
  parallel downloads; file list from the storage listing, `scripts/list.py`). 4,338,910 astrometric orbits.
- Same rules as TTS-0067: solution type Orbital or AstroSpectroSB1, period 10-1000 days, parallax above 5 sigma,
  orbit significance above 10, tilt 80-100 degrees (DR4 gives the tilt directly): **192,807**.
- With a TESS-SPOC full-frame light curve (target lists of sectors 1-86, matched within 2" after moving the DR4
  position back to 2000 with Gaia's proper motion; median separation 0.005"): **35,129**.
- G and BP-RP from the TIC (MAST, 28,345 stars queried, ~20 s); main-sequence cut and partner test as TTS-0067:
  the star wobbles more than any partner that shines could make it (the "AMRF" test of Shahaf et al. 2019, light
  ~ mass^3.5, approximate). **679 stars** with a dark partner of 0.39-4.7 Suns (median 0.80). 6,796 of the 35,129 had
  no BP-RP in the TIC and could not be tested (left out).
- 156 of the 679 were already searched in TTS-0067 (DR3 orbits). **Slice 1 = the 250 brightest of the other 523**
  (G 6.0-12.5): `data/sample.csv`. The other 273 are in `data/not_yet_searched.csv`.

## Search (scripts/s02_search.py, s04_analyse.py; DIPLO 0.4.0)
- Real run: light curve flipped (2 - flux) so a brightening becomes a dip, then the toolkit's single-dip search
  (2-15 h boxes). Upside-down (null) run: the same search on the unflipped light curve (it finds dips). Identical
  binning, detrending and clipping. 250 searched, **0 unmeasured**.
- Each star's 5 strongest events per run go through the frozen data-quality gates of
  `calibration/single_transit_gates_v4.yaml` (C0, C2-C10). Not applied, as in TTS-0067: the planet-only and
  catalogue gates (K0, K1, C1, P1, P2; A1 only for survivors).
- Cutoff = the higher of the v4 floor for 250 stars (short 24.5, long 15.82) and the highest upside-down event that
  passed the gates: under 6 h **297.3** (set by a real 20%-deep eclipse on TIC 289510896, see below), 6 h and
  longer **15.82** (the floor).
- 349 real events, 11 passed the quality gates, **0 above the cutoff**. Most failed the coverage gate C2 (235:
  sitting at data gaps and sector edges).
- Strongest gated brightening: TIC 28092088 (SES 27.6, 4 h, 0.29%) at TESS time 2123.61 (BTJD). It is above the
  v4 floor (24.5) but far below the cutoff, and it cannot be a lensing flash: DR4 puts this orbit at 97.7 +- 0.8
  degrees, so the white dwarf passes about 33 star-widths from the star's face. Not followed up.

## What the search can find (scripts/s03_inject.py, 1,000 fake flashes)
One fake brightening per star and size, at a random time, lasting the star's predicted flash length (2-15 h), found
only if it passes the same gates and cutoff:

| Flash size | Found | 95% range |
| --- | --- | --- |
| 0.05% | 0/250 | under 1.5% |
| 0.1% | 1/250 | 0.1-2.2% |
| 0.3% | 36/250 | 11-19% |
| 1% | 81/250 | 27-38% |

The predicted flashes for these stars are 0.04-0.54% (10-90%, median 0.15%) and 5-27 h long (median 12.6 h). Fakes
are lost mostly because they are not picked out at all (0.3%: 64 of 250) or land at gaps and sector edges and fail
the coverage (C2) or quality-flag (C4) gates. Lower than TTS-0067 at 0.3% (43/205, 16-27%): the 95% ranges just
touch, and the 0.3% short cutoff here is higher (297 vs 181), so short fakes need more to pass.

## How many flashes should we have seen? (scripts/s06_lineup.py)
A flash needs the orbit within asin(star size / orbit size) of exactly edge-on, typically 0.5-3 degrees. DR4 gives
each tilt with an error (median 0.55 degrees), so for each star we work out the chance it is lined up well
enough: summed over the 250 stars, **16.6** are expected to be lined up, and **12.2** flashes should fall inside
the TESS data. But the lined-up stars are mostly on short orbits where the flash is tiny (0.02-0.1%), and our
recovery at that size is near zero: **expected detections 0.05**. (TTS-0067's rougher count, which only used the
80-100 degree cut, gives 11.8 lined-up flashes in the data here: `numbers.json`, `expected_lensing_stars_seen`.)
The median star's tilt is 8 errors away from the lensing window, so most of the 80-100 degree sample can be ruled
out on geometry alone; a better sample for the next slice would keep only stars whose DR4 tilt allows a flash.

## By-product: deep dips on "dark partner" stars
As in TTS-0067, the upside-down run found real eclipses on stars meant to have a dark partner: 61 stars with
dips deeper than 0.5% (`data/deep_dips.csv`; many fail the quality gates, so many are edge ramps). Passing every
quality gate: TIC 289510896 (20% dips, two 9 days apart, Gaia period 268 d), TIC 100196036 (3-4%, three dips, Gaia
period 343 d). A dark partner cannot make a deep dip, so these are most likely triple systems (the
"dark" partner is a close pair of faint stars) or blends with a neighbour. Not vetted here.

## Note on the shared cache
With the shared cache folder, every light-curve read stalled: the cache's size check walks the whole shared folder,
and on 2 Dec that walk took more than 2 minutes on the network mount (so each worker re-walked it on every write;
107 stars in ~5 min, then none). The search was restarted with `LCCACHE_ROOT` set to a local folder (same light
curves from MAST, nothing written to the shared index). Logged in the ledger findings.

## Records
- Verdicts: runs `2026-12-02_self-lensing-gaia-dr4-dark-companions-s1_8ac548` (real) and `_a57223` (upside-down),
  `search.screened` + `search.ses` per star (250 + 250).
- Numbers: `numbers.json` (`python3 scripts/s04_analyse.py`), `data/lineup.csv` (`s06_lineup.py`), events
  `data/events.csv`, search output `data/search.jsonl`, fakes `data/inject.jsonl`.
- Gaia DR4 bulk files and TESS-SPOC target lists are not kept (2.5 GB; re-download with the URLs above).

## Rerun
Scratch folder: `python3 list.py Gaia/gdr4/Non-single_stars/NssTwoBodyOrbit/ > nss_files.txt`, download the parquet
files into `nss/`, `python3 sel1.py`, `edgeon.py`, `python3 s01a_target_lists.py`, `match.py`, `ticq.py`, `sel2.py`; the sample is
`sample_all.csv`, minus TTS-0067's stars, brightest 250. In the repo: `NUMBA_NUM_THREADS=1 python3
searches/TTS-0153/scripts/s02_search.py`, `s03_inject.py`, `s04_analyse.py`, `TT_MODEL=<model> s05_verdicts.py`,
`s06_lineup.py`.

## Suggested test improvements
None. (Two notes, neither a test weakness: the shared-cache size check is slow on the network mount, and TTS-0067's
`s05_verdicts.py` read `events.csv` with pandas' default missing-value rules, which turn the words `null` and empty
into blanks, so its recorded `search.ses` values all say "no event passed"; its outcome, no survivor, is unchanged.
Both are in the ledger findings.)
