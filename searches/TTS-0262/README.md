# TTS-0262: Prior-art check of all 50 Swarm groups (correction to TTS-0258)

**Result: 8 of the 50 Swarm groups already have an entry in an older catalogue, and 42 are on none of the four we checked. The earlier claim "all 50 are on none" was wrong: it was carried over from the 30 arcsec run (TTS-0251), not checked on the 150 arcsec catalogue.**

- Lists: Washington Double Star catalogue (WDS), Tokovinin's Multiple Star Catalog (MSC), El-Badry and others 2021 wide binaries, SB9 (all through VizieR Harvard; Strasbourg unused), plus SIMBAD (Harvard) for the names found.
- Each list was asked around star A and star B (15 arcsec) and around the pair's midpoint (half the separation plus 15 arcsec). Positions from Gaia DR4 (ESA TAP). Positive controls (a known WDS pair, Castor for MSC, SB9 and SIMBAD, the first rows of El-Badry's list) all answered before the groups were read; a list that failed its control would have been *unmeasured*.
- Result: WDS lists 6 (SWM-002, 006, 020, 021, 024, 031), El-Badry 2 (SWM-017, 044), MSC 0, SB9 0.
- Caveat: a hit means an entry sits within the search circle, not that it is the same pair. WDS positions are rough, so each hit should be read by hand before calling the group "known". SWM-002's WDS entry (KPP1914, seen 1953) was already matched by hand in TTS-0257.
- Not done: hand-matching the other 7 hits; checking the 42 against the wider literature (ADS look-up).

Scripts: `scripts/s01_prior_art.py` (run from this folder). Data: `data/prior_art.json`. Pages that carried the wrong claim now carry a correction: SWARM_METHOD.md and the TTS-0258 README.
