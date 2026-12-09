# TTS-0297: does a ground survey see the dips Gaia listed? (queue Q-0110, ZTF look at Gaia 3-dip stars)

**Result: no dip found. 0 of 14 measured stars (95% range 0-22%) show Gaia's dip in ZTF, at Gaia's rhythm or at another one.**
22 of the 36 stars could not be measured (16 are too far south for ZTF, 6 have no usable ZTF data), so this speaks for 14 stars
only. Prediction (written first): under 1 in 10 would mean Gaia's three-dip lists are mostly not real dips; 1 in 4 or more would
mean they are often real but at another rhythm. The count (0 of 14) sits in the "mostly not" part, but its range reaches 22%, so we
call it **leaning to "mostly not", not settled**. No candidate.

## The idea in plain words
TTS-0226 found that TESS shows no dip at Gaia's rhythm for these 36 Gaia stars, although TESS would have seen a dip that deep
(81% of planted fakes came back). ZTF is a ground survey that watched many of the same stars for years, so it is a second,
independent look. If a dip is real on the star, ZTF should show it too.

## Rule written before the results (`data/RULE_WRITTEN_FIRST.md`, 2:45 PM Pacific, 9 Dec)
A star "shows Gaia's dip" if ZTF shows a dip of the same sign at 3 sigma or more at Gaia's rhythm with depth within a factor of 2
of Gaia's, or a freely found rhythm above the cutoff has every Gaia in-dip reading inside its dip. Under 1 in 10 = mostly not;
1 in 4 or more = often real; between = inconclusive. Not measured = fewer than 100 clean epochs or too noisy to see Gaia's depth.
I did not change the rule after seeing the numbers.

## What was done (`scripts/`, `data/`)
1. Stars: the 36 of TTS-0226's list with no TESS dip on Gaia's rhythm (`data/sample.csv`). Preferring stars with 4 or fewer TESS
   sectors was not applied: the sector count was not at hand, and with only 14 measurable stars every one was used.
2. ZTF r-band light curves from IRSA's service (`data/ztf/`, fetched 9 Dec 2026; g band only if r had under 100 epochs; flag-clean
   epochs, 10-day running median removed). The southern 16 stars are outside ZTF's sky; ASAS-SN was the plan for them but its
   Python client could not be installed in this run, so they are unmeasured, not "no dip".
3. `scripts/analyse.py`: dip at Gaia's own rhythm and a free box search over 0.5-30 d; the cutoff (S/N 8.67, the 99th percentile of
   140 time-shuffled copies: magnitudes shuffled among epochs, same noise, rhythm broken) comes from the shuffled run. Output
   `data/ztf_result.csv`, `data/ztf_cutoff.json`.
4. Planted fakes (`scripts/fakes.py`, `data/ztf_fakes.csv`): Gaia-depth box dips at Gaia's rhythm, random phase, 20 per star.

## What we found
- **0 of 14** measured stars show Gaia's dip (rule a or b); 95% range 0-22% (Wilson). Nearest: TIC 238821502, 2.5 sigma at Gaia's
  rhythm (below 3). TIC 14277809 is 3.7 sigma the wrong way (brighter at Gaia's dip time), not a dip.
- **ZTF could have seen them:** planted Gaia-depth fakes at Gaia's rhythm were recovered 248 of 280 times (88.6%, 84-92%;
  per star 9 to 20 of 20). The weakest are TIC 334173734 (9 of 20), TIC 28170954 (12) and TIC 29070688 (13).
- **Unmeasured (22):** 16 south of ZTF's sky; 3 north with no ZTF curve (TIC 345991490, 158016317, 329602120); 1 with under 100
  epochs (TIC 268778755); 2 too coarse for Gaia's depth (TIC 424431647, 144379144).
- Caveats: ZTF samples sparsely, each Gaia dip lasts only a few hours, and the 14 measured stars are the brighter, northern ones,
  so this is not the whole list. A ground-survey "no dip" at Gaia's rhythm is the same wording as TESS's: for these stars Gaia's
  three low readings are probably not a transit on the star, a suspicion that 14 stars cannot settle.

## Hunch
Hunch: none this run (it adds a second, independent no-dip result to TTS-0226's hunch H-0226; it does not raise a new one).

## Suggested test improvements
none.

## Sources and files
Gaia DR4 readings and `vari_planetary_transit` rows saved by TTS-0225 (ESA bulk files; Heidelberg TAP). ZTF DR light curves from
IRSA (answered first time; no other copy needed). TESS context from TTS-0226. DIPLO 0.17.2 (release commit a58856f, source
pypi-latest; no DIPLO gate was used: this is a survey fold). Verdict run `tts0297-gaia-3dip-ztf`, model claude-sonnet-5-5,
`search.screened` rows (info = measured, unmeasured as stated). TRICERATOPS not applicable (no candidate). Written by hand
(no Platform spend). Run in the hourly slot, about 2:40 to 3:30 PM Pacific, 9 Dec.
