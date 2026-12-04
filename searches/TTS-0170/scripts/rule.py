"""TTS-0170 "measurable" rule. Written and committed BEFORE any Gaia or ZTF light curve was fetched or opened.
Every threshold the count uses is here; analyse.py imports them and may not define its own."""

MIN_IN_TRANSIT = 3        # expected in-transit points in a band for the dip to count as "seen"
SEEN_SNR = 3.0            # depth S/N for "seen" in one band
TESTABLE_SNR = 10.0       # depth S/N needed in BOTH a blue and a red band (same survey) for "colour-testable"
CLIP_SIGMA = 5.0          # epochs further than this many robust sigmas from the band median are dropped (all stars alike)

# Bands. Blue and red must come from the SAME survey, so no cross-survey calibration is ever needed.
BANDS = {
    'gaia': {'blue': 'BP', 'red': 'RP', 'also': ['G']},
    'ztf':  {'blue': 'g',  'red': 'r',  'also': ['i']},   # ZTF 'r' is the red band; 'i' is reported but not used by the rule
}

# Expected in-transit points: N_in = N_epochs * (T14_hours / 24) / P_days. No ephemeris phase is used, so a TOI's
# ephemeris drifting back to Gaia's 2014-2020 epochs cannot change the count.
# Depth S/N: S/N = depth_ppm / (sigma_ppm / sqrt(N_in)), sigma = 1.4826 * MAD of the band's flux, whole light curve,
# after the clip above. Stellar variability stays in sigma (it is noise for this purpose), so the rule is conservative.
