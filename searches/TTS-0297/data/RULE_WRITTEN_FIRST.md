# Rule written before any ground-survey light curve was read (9 Dec 2026, about 2:45 PM Pacific)
Sample: the 36 stars of TTS-0226's list with no TESS dip on Gaia's rhythm (data/sample.csv).
Survey: ZTF (IRSA light-curve service, r band, flag-clean epochs) for Dec above -30; ASAS-SN for the rest only if it answers.
Search: fold each survey curve over periods 0.5-30 d (box search), no rhythm assumed, real and time-shuffled copies (magnitudes
shuffled among the epochs: same noise, rhythm broken). A signal counts only above the 99th percentile of the shuffled copies' best
scores across the same sample.
**Lead rule:** a star "shows Gaia's dip" if (a) at Gaia's own rhythm the survey shows a dip of the same sign at 3 sigma or more with
depth within a factor 2 of Gaia's, or (b) a freely found rhythm above the cutoff has every Gaia in-dip reading inside the survey
dip. Reading: at least 1 in 4 stars = Gaia's dips are often real; under 1 in 10 = mostly not; between = inconclusive.
Stars with under 100 clean epochs, or whose per-epoch noise is too large to see Gaia's depth (3 x noise / depth over 1), are unmeasured.
