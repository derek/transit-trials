# TTS-0303 addendum 1 (written 9 Dec 2026 PT after the counts of PLAN.md were seen, BEFORE the quadruple excess was computed)

Prior art found while searching (step 7): Bashi, Clarke and Belokurov, MNRAS 2026 (arXiv 2604.06317): in Gaia DR3 wide binaries the share of pairs where
BOTH stars are close binaries is kappa = 2.34 (+0.12/-0.11) times what independence gives; strong at outer separations up to 5,000 AU, falling to about 1
at 10,000 AU and wider, and weaker for faster-moving (older, hotter) populations. Our counts already show both-orbit pairs of 58 (fast) and 296 (slow),
more than the 49 and 229 that independence would give, but the groups were not yet split.

Test (exploratory, post-plan): per sample and per separation group of PLAN.md step 3 (angular separation above 4 arcsec), kappa = (pairs with an orbit on
both stars / pairs) / (share of pair stars with an orbit)^2 using Gaia DR4 two-body orbits as the "close binary" flag, with a 95% range from 2,000
bootstrap resamples of pairs.
Prediction (from that paper, not from our data): kappa above 1 (range clear of 1) in the groups under 10,000 AU, in both samples; kappa within the range of 1
at 10,000 AU and wider; kappa of fast pairs below kappa of slow pairs. Our orbit flag is far less complete than theirs and mixes types (astrometric, spectroscopic, eclipsing),
so a weaker or missing excess says little about theirs; a clear excess in a different Gaia release and flag is a replication, labelled as such.
