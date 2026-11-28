# Process notes: circumbinary hunt (2026-11-26)

New or changed process steps, for the transit-trial guide. Model: claude-opus-5-5 throughout.

## Pipeline as run
1. Data: `lccache` only. SPOC 2-min (`spoc2min`) for the 280 CVZ EBs (all downloaded in ~5 min, 0 outages). TIC 53820968 via `tess-spoc`; TIC 64143368 has **no** SPOC FFI light curve, so QLP SAP flux (5 sectors).
2. Eclipse removal (new step): (a) fold at the binary period and mask every ~10-min phase bin below 1 − max(5σ, 500 ppm), padded by the largest measured eclipse-timing shift + 0.02 d; (b) also mask ±(1.5 × catalogue half-width + 0.02 d) around every **measured** eclipse time from the ETV search, and around the linear-ephemeris times shifted by the nearest measured O−C. (c) Divide out the phase-folded binary light curve globally, then again per sector for P < 6.5 d (≥ 4 cycles per sector), which halved the noise on some spotted binaries.
3. Detrend: 30-min bins, 2-day running median. Upward 5σ spikes clipped after flipping in the null run (same rule both ways).
4. Single-dip search: boxes 2-15 h, ≥ 70% filled, SES = depth / MAD-scatter of same-length boxes in that sector. Top 10 clean + top 5 near-gap events per star.
5. Gates E1-E9b (see REPORT). Star-level: single-dip cutoff and multi-dip statistic S_k (k = 2-5).

## Cutoffs (from the upside-down run, `data/threshold.json`)
- Null maximum single SES after gates: 35.4, from 5 "heavy-tailed" stars (flaring/variable). Survey-wide Gumbel 0.1% level: 15.7.
- **Rule chosen before looking at real survivors:** each star's cutoff = max(15.7, that star's own null maximum). Multi-dip cutoffs = maximum over the non-heavy null stars: S2 19.8, S3 21.6, S4 23.2, S5 24.1 (each at least the previous). After the rule, the null run detects 0 stars.
- S4/S5 were added after seeing TOI-1338 b missed at S3 (it has 6-7 good dips). Their cutoffs come from the null like the others; disclosed here because the change was made after looking at a known answer.

## Things that went wrong (and the fixes)
- **Periodicity gate killed the known planet.** First version flagged ≥ 3 dips on any strict period down to 0.5 d with 72-min tolerance. With ~10 dips per star that happens by chance, and it removed every TOI-1338 b dip (and loosened the null). Fix: ≥ 4 matches **and** a binomial chance probability × number of trials < 0.001. Lesson: any "is it periodic?" gate needs a chance-coincidence calculation; test it on a known non-strictly-periodic signal.
- **Drifting eclipses leak through.** TIC 55652896's eclipses drift by ~0.5 d over 7 years and its ETV timing file was unreliable (χ²r ~ 10¹¹), so neither the phase mask nor the all-cycle fold caught them. Added the nearby-cycle fold (±5 binary cycles) and E9b (train spaced by whole binary periods with drift tolerance 0.1 d + 2×10⁻⁴ × separation). Two of its dips still passed and were removed by hand. Lesson: check the ETV fit quality before trusting measured eclipse times as a mask.
- **Wrong catalogue periods leak through.** TIC 396720998 (catalogue 32.271 d, true 32.377 d). Fix for the toolkit: re-fit each binary's period from its own data before masking.
- **Common-mode gate too narrow.** E2 asks whether ≥ 3 other stars dip > 5σ in the *same* box; the glitch at BTJD 3062.7 moved between box lengths in other stars and only 1 hit > 5σ, though 33 of 143 dipped > 3σ. Fix for next time: count > 3σ dips over ±0.5 d and compare with that time's fraction in the null.
- **Coincidence costs real dips.** One TOI-1338 b transit (BTJD 3932.7) fails E2 because a camera-wide glitch happened 10 hours later. Accepted: E2 is meant to be strict.
- Two stars could not be searched: TIC 197886566 (all data inside eclipse masks: contact-like binary) and, until fixed, TIC 280097543 (no catalogue epoch; now phase-mask only). Recorded as unmeasured / searched.
- The CVZ EB catalogue includes hot-Jupiter hosts (WASP-62, WASP-100, WASP-126...) as "EBs": their planet transits are masked as eclipses. Harmless here; worth knowing for other uses of that list.

## Completeness (must travel with the negative result)
- 846 injected trapezoid dips (300-5,000 ppm, 3-12 h, random times): detected 0% below 1,000 ppm, 1.5% at 1,000-2,000, 9% at 2,000-3,500, 21% at 3,500-5,000 ppm. Passing the cheap gates alone: 4/18/31/32%. Main losses: eclipse masks (median 23% of each light curve), near-gap rule, residual binary noise.
- Known answer: TOI-1338 b found but **not detected** (S5 23.7 < 24.1).

## For the shared toolkit
1. Per-binary period re-fit and ETV-quality check before eclipse masking.
2. A proper circumbinary transit model search (dip times predicted from the binary orbit, as in QATS / CB-BLS), instead of free single dips; this is what would recover TOI-1338 b.
3. Common-mode gate on a fractional, time-windowed basis.
4. Near-gap rule costs about a third of real dips; a ramp model at gap edges could recover some.

## Verdicts table
Sample `circumbinary-cvz-ebs`; real, inverted and injected runs. The first three runs written were superseded (fix of TIC 280097543 and a rounding issue that marked one null star as detected). `code_version` hash in those rows was taken before the TIC 280097543 fix; the scripts here are the final versions. New test names added to `tests.csv`: `cbp.eclipse_leftover`, `cbp.sap_match`, `cbp.periodic`, `cbp.multi_event`.

## Not done (not needed, since no survivor reached that stage)
Pixel host fits, faint-neighbour limits, SkyBoT asteroid look-ups (CVZ is near the ecliptic pole; asteroids are rare there anyway), ADS search.
