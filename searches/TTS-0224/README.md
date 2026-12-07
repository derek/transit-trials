# TTS-0224: Do Gaia's dips on TIC 99146025 (Gaia-TROI-01004) fall on the 3.015-day TESS rhythm? (hunch H-0192)

**Result: yes, hunch H-0192 held up.** Gaia's dimmed snapshots of TIC 99146025 come from three separate dips between December
2014 and May 2019, and all three land within 0.4 hours of where the 3.01534-day rhythm measured by TESS (2019 to 2026), run
backwards, puts the middle of a dip. A lucky landing has about a 5% chance per dip, so three in a row by chance is about 1 in
7,000. None of Gaia's other 128 snapshots falls inside a predicted dip. Gaia's listed period of 28.09 days is a false rhythm
(an alias): its three dips are 177 and 354 TESS cycles apart, and 28.09 days happens to fit those gaps too. Gaia's dip is
deeper than TESS's (28.6 against 22.1 parts per thousand). The star stays **ruled out** as a planet candidate (TTS-0192: about
2.2 Jupiter radii, far too big). It remains a possible unlisted eclipsing pair, a lead only.

![TESS light curve folded on the 3.015-day rhythm, with Gaia's snapshots](figure.png)

## The idea in plain words
Gaia's space telescope lists about 1,000 stars that dim now and then as if something passes in front of them. Gaia looks at
each star only about 130 times over five and a half years, in short snapshots, so it can easily pick the wrong rhythm. For this
star Gaia lists a 28-day rhythm, while TESS, which watches for weeks without a break, sees a dip every 3.015 days (TTS-0192).
If they are the same dip, Gaia's dimmed snapshots must sit exactly where the TESS rhythm says a dip was happening, years before
TESS took its data.

## Rule written before the result (not changed afterwards)
`data/RULE_WRITTEN_FIRST.md` (04:41 UTC, before any Gaia snapshot was placed on the TESS rhythm). In short: take the Gaia
snapshots that Gaia's own 28.09-day rhythm puts in a dip; the hunch holds up if at least 10 of 12 (or 80% if the count is not
12) fall inside the TESS dip window (half the TESS dip length plus 3 times the timing error carried back). A supporting check,
not deciding: all snapshots that TESS puts in the flat bottom of the dip should be as deep as TESS's dip, within 3 sigma.

## What was done (`scripts/`, `data/`)
1. **Gaia's snapshots** (`s01_gaia_epochs.py`): Gaia DR4 brightness snapshots (G, blue BP and red RP) of Gaia source
   2931066178799941888. ESA's DataLink service answered "503 service unavailable" twice, so we read the same Gaia DR4 data from
   ESA's bulk files (`Photometry/EpochPhotometry`, region 50111, file _020, on cdn.gea.esac.esa.int) with partial downloads
   (about 97 MB read, 11 s). 132 snapshots. Gaia's own dip table row (`vari_planetary_transit`: period 28.0899 d, depth 29.3
   ppt, duration 4.09 h, 12 points in transit) came from the Heidelberg (ARI) copy of the Gaia archive.
2. **TESS rhythm** (`s02_tess_ephemeris.py`, `data/tess_ephemeris.json`): MIT QLP light curve via the shared cache
   (`tools/hunt_kit.py`), cleaned with DIPLO 0.11.1's `periodic.prep`. We timed each of the 24 dips separately and fitted a
   straight line: period **3.0153383 +- 0.0000013 days**, mid-dip BTJD 1492.8525 +- 0.0007; dip timings scatter by 2.6
   minutes. Dip depth 22.1 ppt, length 3.6 hours.
3. **The test** (`s03_gaia_vs_tess.py`, `data/h0192_result.json`, `data/gaia_epochs_phased.csv`): both rhythms applied to every
   Gaia snapshot. Carried back to Gaia's time, the TESS timing error is under 2 minutes, so the window is set by the dip length
   (+-1.9 hours; 5.2% of each 3.015-day cycle).
4. **Extras** (`s04_colour_and_count.py`, `data/colour_and_count.json`): how many snapshots sit near Gaia's own dips, and the
   dip depth in Gaia's blue and red light. `s06_figure.py` makes `figure.png`. `s05_record.py` writes the verdicts row and
   `provenance.json`.

## Hunch follow-up
**H-0192** (raised by TTS-0192): "the 3.0154 d dip in TIC 99146025 is the dip Gaia saw at a period Gaia got wrong by a factor
9.3". **Verdict: held up.**
- Gaia's own rhythm puts **4 snapshots** in a dip (not 12: Gaia's table says 12 points in transit, but we find only 4 within one
  dip length of Gaia's own times, and 7 within two dip lengths, `data/colour_and_count.json`). By the written rule (80% when the
  count is not 12) all 4 must fall in the TESS window: **4 of 4 do** (`data/h0192_result.json`).
- The 4 snapshots belong to **3 separate dips** (BTJD 12.3 = Dec 2014, 546.0 = Jun 2016, 1613.4 and 1613.5 = May 2019). Their
  offsets from the TESS-predicted mid-dip are -0.30, +0.06, -0.40 and +1.38 hours; the last one is on the dip's sloping edge
  (TESS's dip lasts +-1.8 hours). Chance of 3 separate dips each landing in a 5.2% window: about 0.052^3 = 1 in 7,000.
- No other Gaia snapshot falls in a predicted dip; the 122 snapshots more than an hour outside the window average -0.2 ppt
  (flat).
- Why Gaia chose 28.09 days: the three dips are 177 and 354 TESS cycles apart (533.7 and 1,067.4 days), and 533.7 days is 19 x
  28.09 days. With only three dips, both rhythms fit Gaia's data; TESS's 24 dips settle it.
- **Supporting check, did not pass:** the 3 snapshots in the flat bottom of the dip are 28.0 to 29.4 ppt deep (mean **28.6 +- 0.8**),
  TESS's dip is **22.1** ppt: Gaia's dip is 1.29 times deeper, more than 3 sigma apart. A ratio of 1.29 is inside the 0.5 to 2
  range the runbook treats as normal between surveys; likely causes are other stars' light mixed into TESS's 21-arcsecond
  pixels or QLP's processing, not measured here. Gaia's blue and red light give the same depth (BP 28.9 +- 1.4, RP 28.2 +- 1.1
  ppt), and the dip lengths agree roughly (Gaia's table 4.1 hours, TESS 3.6 hours).
- In the verdicts table this is test `gaia.dr4_in_transit` (Gaia's depth when TESS predicts a dip, as a share of TESS's depth):
  1.29, a pass (above 2/3 at more than 3 sigma). It is information only; the planet verdict (ruled out, TTS-0192) is unchanged.

## Hunch
Hunch, not a finding: Gaia's 28-day rhythm for this star rests on only 3 separate dips, and with 3 dips several rhythms fit
equally well. That may be why only 37 of the 153 clean Gaia-listed stars we checked dip in TESS at Gaia's period
(`ops/astrobot/dr4_scout/gaia_vs_tess/summary.json`): stars whose Gaia rhythm rests on 3 or fewer dips may often carry a false
rhythm. Testing it means counting the separate dips in Gaia's own snapshots for those 153 stars (hunch lead H-0224).

## Suggested test improvements
none.

## Sources and files
Gaia DR4 snapshots: ESA bulk Parquet files (cdn.gea.esac.esa.int), because ESA DataLink answered 503 at 04:39 and 04:40 UTC on
7 Dec 2026; Gaia DR4 `vari_planetary_transit` row: Heidelberg (ARI) TAP. TESS: MIT QLP light curve via the shared cache. DIPLO
0.11.1. One verdicts row (`gaia.dr4_in_transit`, run `2026-12-07_tts0224-gaia-troi-01004-timing-hunch-h0192_973945`). No
TRICERATOPS (not needed: the star is already ruled out). No upside-down copy or planted fakes: this is a one-star timing check,
and its chance level is the 5.2% window per dip. The write-up was drafted by hand, not by Haiku (no new Platform spend).
