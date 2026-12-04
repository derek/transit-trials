# TTS-0171 rule: what counts as "measurable in colour"

Written 4 Dec 2026 and committed before any Gaia DR4 or ZTF light curve was fetched or opened. The numbers are in
`scripts/rule.py`; this file says them in words. If a number changes later, it is a new version, not an edit.

**Question.** For how many of our stars could a dip be measured in at least two colours today?

**Stars.**
1. Case stars (`cases/TTC-*`) whose `case.yaml` gives a period and a dip depth. Triple-star cases with no single
   period and depth are listed as "no period or depth" and not counted.
2. The development half of the settled small-TOI answer key (`searches/TTS-0055/data/answer_key_small.jsonl.gz`),
   chosen with `scorecard.dev_half(tic)`. The locked half is never opened.

**Inputs per star.** Period P, dip length T14 and depth. Answer key: P and T14 from the TOI row; depth from the
TOI planet radius and our star radius, (Rp/R*)^2, or, if the radius is missing, from the star's own recorded depth.
Cases: from `case.yaml`; a missing T14 is computed for a central transit from the TIC star's radius and mass.

**Sources and colours.** Gaia DR4 epoch photometry (blue = BP, red = RP, plus G) and ZTF (blue = g, red = r, plus
i), from the IRSA light-curve service. A blue and a red band must come from the same survey.

**Per band.** Expected in-transit points N_in = (epochs kept) x T14 / P. Depth S/N = depth / (noise / sqrt(N_in)),
with noise the robust scatter (1.4826 x MAD) of that band's light curve after dropping epochs more than 5 robust
sigma from the median. Variability stays in the noise.

- **Seen in a band:** N_in >= 3 and depth S/N >= 3.
- **Colour-testable:** the same survey has BOTH its blue and its red band with N_in >= 3 and depth S/N >= 10.
- **Colour-seen:** blue and red both "seen" (S/N >= 3) but not both >= 10. Information only; it would not support a test.

**Reported.** Counts and Wilson 95% ranges overall and per group (cases; answer-key planets; answer-key false alarms),
split by survey; the stars with no data in a survey (ZTF covers only Dec above about -30 degrees); the median
colour-ratio precision of those that are testable. A server that fails is "not measured", never a pass, and another
copy of the data is tried first.

**Caveats written in advance.** Gaia observed 2014-2020 (about 70 epochs per star), ZTF 2018 onward. Because no
ephemeris phase is used, this counts stars that *could* be tested, not stars whose actual in-transit epochs have
been checked. Depths are the planet's (or eclipse's) as listed, undiluted. Bright stars (G below about 12-13) are
saturated or poorly measured by ZTF.
