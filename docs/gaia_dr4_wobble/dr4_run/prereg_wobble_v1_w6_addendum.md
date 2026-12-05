# Addendum: W6 v1.1 (own refit noise model), 3 Dec 2026

Approved by the project lead on 3 Dec 2026 at 06:55 UTC (decision card "Use the approved black-hole noise fix for the wobble refit too?" -> "Yes, same fix").

motivated_by: W6 calls the frozen black-hole refit (bh_gb5.refit). Its input step adds Gaia's single-star AGIS excess noise to every CCD error; in DR4 that number is inflated by the orbit itself, which made GB5 v1 fail all three must-pass black holes (blackholes/prereg_bh_v1_gb5_addendum.md, approved 2 Dec 18:52Z).

## Change (the only one)
W6 input = the GB5 v1.1 input step (scripts/bh_gb5_jitter.py transits_v11): combined CCD centroid error, no AGIS excess noise, plus one per-star jitter set so the best orbit fit has chi2/dof = 1. Everything else in W6 (bh_gb5.refit unchanged: 20 random starts, 200-copy shuffle null, jackknife, period agreement) and every threshold is unchanged. Switch: env W6_V11=1 in dayone_wobble.py slow.

## Acceptance (decided before any lead is refit)
1. Every must-keep known answer with a DR4 orbit (GJ 876 b, BD-17 63 b, HD 68638 A b, HD 91669 b, BD-00 4475 b, TYC 4998-437-1 b, HIP 105707 b, DENIS J0823 b) is refit first; each must come out with W6 pass. Any failure -> W6 stays unmeasured for all leads.
2. Leads may then be refit; no lead becomes Vetted until the frozen 100-single-star control has been run and summarised under v1.1.

## Acceptance-1 ruling (3 Dec 07:48Z, project lead)
DENIS J0823 b: orbit refit holds; W6 unmeasured only because the host has no mass. Counted as meeting acceptance 1. TYC 4998-437-1 b must still pass.
