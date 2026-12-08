# TTS-0254: follow-up of TTS-0251 (wide ring, and our own refit of the 50 unlisted pairs)

**Result: groundwork; the finished results and the Swarm Method catalogue are in [TTS-0258](../TTS-0258/README.md).** The 150 arcsec ring on the real sky recovers Swarm with its far group of stars (114 arcsec, sideways speed gap 0.53 km/s against a limit of 2.7), and returns 228 pairs. The shifted-sky controls and the refit of the 100 stars in the 50 unlisted pairs run in GitHub Actions (`.github/workflows/tts0254-refit.yml`); this page is rewritten when they finish.

## What is here
- `scripts/s02_wide.py`: the pairing with a 150 arcsec ring, the neighbour taken from either Gaia DR4 orbit table; the speed limit scales with the separation. Real sky in `data/wide_real.json`. Run in 10-degree sky slices because the archive stops a query after 60 seconds.
- `scripts/s03_refit.py`: from-scratch refit of a star's Gaia DR4 per-visit positions (ESA bulk files, `ops/gaia-dr4/scripts/bh_gb5.py`) with 60 shuffled copies. Tested on Gaia 2499706288084200832: our fit gives 306.94 d, e 0.59, a0 2.04 mas; Gaia lists 306.99 d, 0.57, 2.01 mas.
- `data/unlisted_pairs.json`: the 50 pairs of TTS-0251 that are on none of WDS, MSC, El-Badry or SB9.

Method and first results: [TTS-0251](../TTS-0251/README.md). Write-up by Claude (Sonnet 5.5).
