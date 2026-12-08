# Circumbinary hunt TTS-0241: staging (moves to searches/TTS-0241/ when results are in)

Pool: Prša+2022 TESS eclipsing-binary catalogue (VizieR J/ApJS/258/16, Harvard mirror: the Strasbourg TAP did not answer on
8 Dec 2026), detached (morphology < 0.5), period 1.5-40 d, 3 or more sectors, not one of the 282 stars of TTS-0006/TTS-0028,
and not on a planet list (TOI, CTOI, NASA confirmed, T16, Gaia DR4 transit/wobble/compact, SIMBAD planet type): 273 stars of 382
(`data/prefilter.csv`, `data/to_hunt.csv`; `tools/prefilter.py`, EB-list membership is the pool itself so does not count as listed).
Method: the frozen circumbinary search and gates v1, unchanged. Real, upside-down and one planted fake per star:
`scripts/run_sample.py` (workflow `Circumbinary hunt TTS-0241`).
Check run 8 Dec 2026: TOI-1338 b recovered on 40 sectors of today's data (P 94.14 d, signal 30.0, 10 passages, passes every gate but K0).
