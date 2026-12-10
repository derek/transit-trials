# TTS-0286 plan addendum 1 (9 Dec 2026, before any DR4 pair was counted; PLAN.md is untouched)

1. Key correction. PLAN.md said the published cuts give about 23,000 rows. That was wrong: it left out the Ramirez and
   Buckley rule sigma_Delta-mu <= 0.12 mas/yr, which needs Gaia's own proper-motion errors (the El-Badry catalogue has
   no error columns for it in the table we pulled). With it, the key is 9,735 rows (9,728 with the other common formula
   for the error), against the 9,637 they report: the published sample is reproduced to 1%. The key is these 9,735.
2. sigma_Delta-mu is the propagated error of |Delta mu| from the four proper-motion errors (the standard formula).
3. Shifted-sky control counting: a chance pair appears twice among ordered (star, shifted copy) pairs, so the control
   count per unordered pair is the mean over the four offsets divided by 2.
4. 645 key rows (3%) had no row in our DR3 download (they fail the parallax or speed cut on Gaia's own numbers) and are
   outside the 9,735. Counted as misses at the observed 48% sigma pass rate they add about 310 rows to the key.
