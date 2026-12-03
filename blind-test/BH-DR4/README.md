# Blind test: Gaia DR4 binary orbits (BT-01 to BT-60)

Sixty anonymised Gaia DR4 two-body orbits. Each folder `input/BT-NN/` holds:

- `orbit.json`: the orbit elements as published (period in days, eccentricity, Thiele-Innes constants A, B, F, G in mas, orbit parallax in mas, time of periastron in days since JD 2455197.5, with their errors, and the orbit significance).
- `epoch_astrometry.csv`: one row per scan (transit): time in days since JD 2455197.5 (TCB, barycentric), scan position angle in degrees, along-scan parallax factor, along-scan centroid position and its error in mas, the source's AGIS excess noise in mas, number of CCDs used, and G magnitude of that transit. Only CCD transits used by the astrometric solution are included, combined per scan with inverse-variance weights.
- `photometry.json`: mean G, BP-RP, and parallax (mas).

Source IDs, sky positions, names and solution-type labels have been removed. The answer key is sealed outside this repository; its SHA-256 is in `HASHES.txt`.
