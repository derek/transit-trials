# TTS-0303 Wide pairs with a measured inner orbit (frozen plan, 9 Dec 2026 Pacific, before any orbit match was made)

Derek asked for this follow-up on 9 Dec 2026 (5:40 PM Pacific, "Just 1"). It uses the wide-pair lists of the Fragile pairs steps
(fast pairs: TTS-0286 `data/dr4_pairs.csv`, 22,388 pairs; slow nearby pairs: TTS-0299 `data/dr4_pairs.csv`, 34,834 pairs) as a catalogue, not as a
dark matter test. What was already seen: only how many pair stars carry any hidden-partner flag (RUWE, RV scatter or presence in a Gaia non-single-star
table) in the three middle bins. No orbit values (period, eccentricity, type) were read and no star was matched to the Swarm lists or TESS.

## Idea
A wide pair whose member also has a Gaia DR4 orbit solution (`gaiadr4.nss_two_body_orbit`) is a triple (or more) with a measured inner orbit and a measured
outer separation. Count them, test whether having a close companion goes with how wide the outer pair is, and list the unusual ones as leads.

## Steps
1. Match every star of both pair lists (all separations in the lists) to `gaiadr4.nss_two_body_orbit` at ESA's archive. Keep solution type, period,
   eccentricity, their errors, significance and mass function. A failed table query is unmeasured, not zero.
2. Counts: pairs with an orbit on one star, on both stars (two measured inner orbits), by solution type, for each sample.
3. Separation trend. To keep the neighbour from disturbing Gaia's orbit fitting, use only pairs with angular separation above 4 arcsec. Per sample, the share
   of pair stars with an orbit in four separation groups: under 3,000 AU, 3,000-10,000, 10,000-30,000, 30,000 AU and wider (the widest group also holds
   the most chance pairs: step 1 and step 3 false-pair rates are quoted beside it). Wilson 95% ranges.
4. Control (slow sample only, the star list is on disk): for each slow pair star, one star of the TTS-0299 slow star list that is in no pair, nearest in
   G magnitude among stars within 10% in parallax (no star reused). The same orbit match on the controls gives the orbit share of comparable unpaired stars.
   The fast sample has no control (its star list is not on this machine): unmeasured.
5. Leads list (no claims): (a) pairs where both stars have an orbit; (b) orbits whose mass function is above 0.5 solar masses (an unseen companion that
   would be heavy if real; many such Gaia solutions are spurious, so these are leads until checked); (c) inner period above 1,000 days with eccentricity
   above 0.8. For each: check SIMBAD and the literature before any wording; nothing leaves the project.
6. Cross-dataset ties: (a) pair stars that are also in the Swarm catalogue (`swarm_catalog_v3.csv`, `swarm_catalog_v4_pairs051-229.csv`) or its
   neighbour-signal list; (b) pair stars within 5 arcsec of a TOI or community TOI position (ExoFOP list, positions moved to epoch 2000 with Gaia motions),
   quoting the list's fetch time; (c) pair stars with an orbit that are in Gaia's eclipsing-binary table if DR4 serves one (else unmeasured).
7. Prior art: literature search for DR4 or DR3 studies of close binaries inside wide binaries (for example Hwang et al. 2020, Tokovinin's triples
   statistics, El-Badry's wide-binary work). "Nothing found" is unmeasured, never proof of novelty.

## Predictions (written before looking)
P1. Slow pair stars have an orbit more often than their matched unpaired controls (wide pairs are known to hold extra close binaries), by a factor between
    1.2 and 3. If the 95% ranges overlap, P1 is not supported.
P2. Above 4 arcsec, the orbit share does not change with outer separation: the four groups' 95% ranges overlap in each sample. A share that falls or
    rises steadily across the groups, with the end groups' ranges not overlapping, means P2 is wrong.
P3. Fewer than 10 pairs in each sample have an orbit on both stars.
P4. None of the leads in 5(b) is a new dark-companion candidate after the checks: each is either already published or has a weak solution
    (significance under 20 or goodness-of-fit above 5). This is the pessimistic default.

## Limits said in advance
Gaia's orbit list is very incomplete and its completeness depends on brightness, distance and period, so shares are comparisons between like stars, never
true triple fractions. The hidden-partner clean-up of the earlier steps is NOT applied here (it would remove exactly these stars). The widest group has
chance pairs. No sealed data, no cutoffs changed, results PR only. Does not use DIPLO (no light-curve search); TESS is touched only through the TOI lists.
