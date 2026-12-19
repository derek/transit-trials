# TTC-0046 Veil: TIC 165281735 (Gaia DR4 728670102601913728)

**Result: Unconfirmed signal.** A Sun-like star, about 2,500 light-years away in Leo, fades by up to 99% of its
light for weeks at a time. Three surveys saw it over 20 years, and the fades crowd into a window that returns every
108.8 days. The dimming is nearly the same in blue and red light, and the star glows in the infrared like warm dust.
Something dusty crosses in front of it about once per 109-day orbit. What makes and holds that dust is not known.

All numbers below come from [search TTS-0317](../../searches/TTS-0317/README.md): `numbers.json`, recomputed from the
raw survey files by `scripts/headline_numbers.py`, and `data/clock_shape.json`.

## What was seen
- **Deep fades in three surveys.** Counting nights at least 0.3 magnitudes (24% of the light) below normal: Catalina
  55 of 174 nights (2005-2016, deepest 5.13 magnitudes, 99% gone), Gaia 15 of 39 (2014-2019, deepest 2.21), ZTF 24 of
  97 (2018-2025, deepest 3.17). That is 94 of 310 nights in all. Gaia and ZTF saw the same fade within a day in
  March-April 2019.
- **The rhythm is looser since 2020.** Split by years, nights faded inside against outside the window are 18 of 28
  against 8 of 41 (2005-2009), 14 of 33 against 6 of 51 (2010-2014), 27 of 39 against 7 of 51 (2015-2019) and 6 of 15
  (95% range 20-64%) against 8 of 52 (8-28%) for 2020-2025. On 11 January 2020 a 94% fade came 51 days before a window
  centre (half a cycle), and one in May 2020 came 39 days early. Earlier fades that far off (2005-2015) were all
  shallow. The recent nights are too few to say whether the rhythm has changed.
- **A fade in April 2025, seen in the infrared.** NASA's SPHEREx survey has 254 public images covering the star
  (April-May 2025, November 2025, April-May 2026). On 25 April 2025 the star was at 16-19% of its normal brightness at
  0.75-0.81 microns (five images), 27% at 1.1 microns, about 50% at 2.5 microns and 76% at 3.8 microns; it was at
  61-67% the next day and back to normal by 7 May. That is 31 days after the middle of its window: just outside it,
  like the September 2024 fade (29-30 days late). Two late fades in a row may be chance or a shift; two cannot say.
- **The dust grains are large.** Gaia DR4's pass-by-pass spectra (80 passes, 30 of them dimmed) give a smooth dimming
  curve with no feature: violet (0.38 microns) is dimmed only 1.36 times as much as 0.85 microns, where ordinary
  interstellar dust would give about 3 times. In the SPHEREx fade the dimming at 2.5 microns was 0.39 times that at
  0.8 microns. Nearly grey in visible light and weaker beyond about 1 micron is what grains about a micron across or
  larger do. This is a reading of the curve's shape, not a fitted grain model, and the SPHEREx numbers are quick box
  photometry.
- **A loose 109-day rhythm.** Scanning trial periods, the window with the most extra fading inside it comes back every
  108.78 days (95% range 108.51-109.00, from resampling whole cycles). Inside the ±22-day window 57% of nights are
  faded (95% range 48-66%); outside, 15% (11-20%). That split uses the same nights the period was fitted on, so it
  shows the size of the effect rather than testing it. Two checks that do test it: the window's middle, fitted
  separately on 2005-2010, 2011-2016 and 2017-2025, lands within 1.5 days of the same clock; and a 109.15-day window
  made elsewhere, applied unchanged to Catalina's 2005-2011 nights, finds 50% faded inside against 21% outside
  (p = 0.002).
- **Not clockwork.** Single fades come two to three weeks early or late, and some happen outside the window,
  including two 9-10% dips in TESS sector 48 (early 2022). The average fade lasts about six weeks and is roughly
  symmetric.
- **Grey dimming.** On 19 faded Gaia passes, blue light dims only 1.16 times as much as red. Ordinary space dust
  dims blue light much more. Grains much bigger than ordinary dust, or clumps too thick for any light to pass,
  dim all colours alike.
- **Warm dust.** WISE sees about 32% extra light at 4.6 microns and about 7 times the star's own light at 12 microns.
  A rough fit gives dust near 500 K (about 230 degrees C) holding about 2% of the star's light. WISE also caught
  infrared dips in 2010 and 2016.

## What it rules out
- **A neighbouring star.** Gaia finds no other source within 30 arcseconds, and the star's measured position stays
  put while it fades.
- **A heavy companion on the 109-day orbit.** Gaia's 77 position measurements show no wobble. Planted wobbles of
  0.15 milliarcseconds are found 187 times in 200, so anything orbiting there is under about 0.3 to 0.45 times the
  Sun's mass. A brown dwarf, a planet or a small faint star is still allowed.
- **An obviously young star.** Gaia shows no hydrogen-alpha emission and low activity. The star moves 50-70 km/s
  relative to the stars round the Sun, fast for a young star. Its age is not measured, though.

## What it might be
At 109 days the orbit is about 0.43 times the Earth's distance from the Sun. The dusty stretch covers about 40% of
the orbit. Readings that fit, in rough order: an unseen body shedding dust along its orbit; debris from a collision
between rocky bodies; a dusty disk round a small companion; or a young star's dusty disk (less likely given its
speed and quiet spectrum). Similar stars in the literature include RZ Piscium and ASASSN-21qj. A spectrum of the
star would tell most of these apart.

## Already known?

**Credit.** This star was first pointed out by David J. Alba (@noemascope), who found it while scanning the
variable stars in Gaia DR4 and [posted about it on X on 9 December 2026](https://x.com/noemascope/status/2130684238311600564).
Curious explorers in the [Skydex Discord](https://skydex.org/) dug into it too. This case is a follow-up look at their find, not an independent one.
Four catalogues list the star as variable, none with an explanation, and no paper is about it
([literature look-up](literature/literature_lookup.json), 10 December 2026):
- ATLAS (Heinze et al. 2018): irregular candidate variable ATO J156.4449+27.0545. Its automatic period search, over
  about two years, gave 205.5 days, with 102.8 days as an alternative. Those are close to twice and once our
  108.8-day rhythm, from far fewer cycles.
- WISE (Petrosky et al. 2021; Chen et al. 2018): infrared brightness swinging by 0.8 magnitudes, mostly as fades;
  no period found.
- Gaia DR2's large-amplitude variables (Mowlavi et al. 2021), with no type assigned.

Not in SIMBAD, VSX, or three published searches for dimming Sun-like stars. Not reached: ASAS-SN and ATLAS light
curves. What looks new here is the 20-year rhythm, the grey colour and the dust reading. Nothing found is never
proof that a find is new.

## Forecast (written 10 December 2026)
The next fade window is **16 December 2026 to 29 January 2027** (middle 7 January), then 4 April to 18 May 2027.
Expect fades of 24% or more on about half the nights inside it, and on under a fifth outside. A well-watched window
with no fades would count against the rhythm.

## How it was done
One star, asked about by the project lead. Data: Gaia DR4 (ESA archive; the Heidelberg copy gave errors), ZTF and
WISE (IRSA), Catalina CSDR2 (Caltech), TESS images (MAST). DIPLO 0.20.1 built the TESS light curve and found no
repeating transit, which is correct: it is built for planets, not fades. Model: claude-opus-5-5.
Corrections made along the way are listed in the search README.
