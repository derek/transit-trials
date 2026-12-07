# Gaia DR4 vs TESS: the pooled numbers (6 Dec 2026)

**Result: of the 153 measured stars on the 160-star clean list of Gaia DR4 transit candidates that are on no NASA list,
37 dip at Gaia's period in TESS (24%, 95% range 18-32%), and none is a planet candidate.** All 37 are giant-sized, show
signs of two stars, are already on another published list, are our own case Goliath, or (4 stars) are small signals whose
Gaia depth is 5-12 times the TESS depth, the pattern that turned out to be a diluted giant-sized dip in TTS-0208.

`analyse.py` pools the per-star files of the hunts TTS-0186 to TTS-0208 (ledger line B28) under one rule, the one used
since TTS-0198 (fold signal-to-noise at Gaia's period at least 7 and more than twice the upside-down fold). It writes
`stars.csv` (one row per star) and `summary.json` (every number in the write-up). Outcomes of the dipping stars are copied
from each search README, not re-judged. It reads `searches/TTS-0208/`, which arrives with PR #522.

Plain-English write-up for the project lead: an artifact page linked from the project thread "Write the Gaia vs TESS
analysis".

Notes found while pooling:
- Two clean-list stars were never measured: TTS-0203 says Gaia-TROI-00030 and TTS-0204 says Gaia-TROI-01124 were "already
  checked in TTS-0192", but TTS-0192 checked 00929 and 01293, not those two. Five more have no usable TESS light curve.
- Pooled under one rule the count differs slightly from the hunts' running count (36 of 141), which excluded our own case
  and started at TTS-0198's rule; the bright14, ultra-short and long-period runs (TTS-0186 to 0192) had their own rules.
