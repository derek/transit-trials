# TTS-0320: Do the lonely dips of two listed stars fit their Gaia wobble orbits? (Q-0113)

**Result: one clear fit, one consistent but not decisive, one not measured. CTOI 13344668.01's dip falls 0.8 days from the
crossing time that our own fit of Gaia's per-pass positions allows, and lasts as long as that crossing should (3.4 h seen,
3.8 h predicted); a random date would land that close only 2.4% of the time. CTOI 155947147.01's dip is 3.0 days from an
allowed crossing (a random date: 14%), so it fits but proves nothing. HD 178911 B is not measured: our orbit fit for it
hits its eccentricity limit and its dip is weak. Gaia's own brightness readings show no second dip for any of the three,
but they cover only 36-49% of each orbit's possible crossing times, so that is not a test.** None of this makes anything a
planet: both CTOI companions are 63-76 Jupiter masses (brown dwarf or small star if dark), and all three stars were already
on lists we read.

## The idea in plain words
Gaia saw these stars wobble on the sky as if an unseen companion tugs them every 71 to 142 days. TESS saw one lonely dip on
each (found in [TTS-0229](../TTS-0229/README.md)). If the dip is that companion crossing the star, it must happen when
Gaia's orbit says the companion is in front of the star (two moments per orbit, "conjunction A and B"), and the crossing
should last about as long as the orbit's speed implies. This is a labelled check of known objects: the stars are listed, so
this tests the method, not a new claim.

## What was done (repeating the TTS-0229 steps; scripts in `../TTS-0229/scripts/`, plus the three small files here)
1. **Gaia's per-pass positions** (ESA bulk Parquet files, Golden sample, `s09`): 102, 114 and 126 passes. No server
   outage; ESA's copy was the only source used.
2. **Our own orbit fit from scratch**, blind to the dip time (`s10`), free eccentricity and circular, 300 bootstrap refits.
   The dip time is used only afterwards, to measure its offset from conjunctions A and B.
3. **Dip shape** (`shape.py`, a copy of `s14` with a wider window and bounds): trapezoid fit to the TESS-SPOC light curve.
4. **Predicted crossing length** at each conjunction for a Jupiter-size object (`pred_t14.py`, the `s13` formulas).
5. **Gaia brightness readings** (`s12`, then `gaia_phot.py`): low readings, and how many readings fall inside the 95%
   window of each conjunction.

## Numbers (`numbers.json`)
| | CTOI 13344668.01 (TIC 13344668) | CTOI 155947147.01 (TIC 155947147) | HD 178911 B (TIC 42812945) |
|---|---|---|---|
| Gaia period, catalogue | 141.67 d, 76 Jupiter masses | 85.57 d, 63 Jupiter masses | 71.50 d, 8.6 Jupiter masses |
| Our fit, free eccentricity (95% range of period) | 141.55 d (141.3-141.8), e 0.71, chi2 83 for 90 | 85.66 d (85.1-85.8), e 0.78, chi2 81 for 79 | 71.51 d, e 0.98 (limit hit), chi2 70 for 88 |
| Circular fit | chi2 147 (worse) | chi2 99 (worse) | chi2 72 (about as good) |
| TESS dip (30-min data except HD 178911) | 2.20% deep, 3.4 +- 0.2 h, BTJD 1445.05; Jupiter-size (1.0 R_J) | 0.89%, 3.8 +- 0.2 h, BTJD 1979.16; 0.8 R_J | 1.3%, 16.8 h, noisy (scatter 0.5%), below the cutoff in TTS-0229 |
| Offset of the dip from conjunction A / B | -16.8 / **-0.8 d** | -9.0 / **-3.0 d** | -18.3 / -23.5 d (circular fit: -3.3 / +32.3) |
| Bootstrap share of refits within 3 d of the dip | A 1%, B **68%** | A 3%, B 16% | A 6%, B 2% |
| Chance a random date is this close to a conjunction | **2.4%** | 14% | no match; not measured |
| Predicted central crossing length at A / B | 6.2 / 3.8 h | 3.4 / 5.1 h | 0.9 / 7.3 h (unreliable fit) |
| Gaia G readings; share of orbit inside 95% window of A / B | 110; 36% / 38%; none low enough | 96; 49% / 49%; none low enough | 121; 95% / 93%; no useful limit |

The crossing lengths are for a central crossing; a crossing off-centre is shorter, which is what both CTOI dips show. At the
best-fit tilt the companion misses the star (impact 2-6 stellar radii) for both CTOIs: Gaia's tilt errors of 3-5 degrees are
larger than the 0.4-0.6 degrees that a crossing needs, so the tilt does not rule a crossing in or out.

**Gaia brightness readings.** Per-reading scatter 0.9, 2.1 and 1.5 ppt. The only readings low by more than half the TESS depth:
TIC 13344668 BTJD 3671.90 (-23.5 ppt, but flagged `transit_proc_flags` 8756, no blue/red values, one of 4 flagged readings:
not counted), TIC 155947147 BTJD 2656.21 (-6.3 ppt with its own error 4.2 ppt: 1.5 sigma, not counted). No second dip.

## What it means
- **Held up (partly):** the prediction was that at least one dip falls inside the allowed crossing time. CTOI 13344668.01
  does, at a 2.4% chance level, with a matching length. (The prediction text said "under about 5% for the most constrained
  star": right for this star, and wrong to suggest the other would also be that tight.)
- **Not shown:** with three stars chosen because they have a dip, one fit at 2.4% is a 1-in-3 look-elsewhere result
  (about 7% that one of three lands this close by luck: 1-(1-0.024)^3). Treat it as supporting evidence, not a detection of the companion's crossing.
- **Spread between methods:** free-eccentricity vs circular fits move the conjunction by 20-40 days; the free fit is far
  better for both CTOIs (chi2 83 vs 147, 81 vs 99), and for HD 178911 B the two cannot be told apart.
- **Tiers:** unchanged. No tier is set here; these stars are on lists, and no vetting tier is awarded by this check.

## Suggested next steps
Predict the next crossing of TIC 13344668 (conjunction B, P 141.55 d) once a cleaner period exists; Gaia's two readings
cannot pin it. A new TESS sector covering a predicted window would test it: the 68% window is about 9 days wide.
