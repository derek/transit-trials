# Zenodo template: Search 4 (black hole) candidate

Ready-made so a candidate from Gaia DR4 day one can be put on record the same day, if Derek wants. Nothing is
uploaded by any helper: Derek uploads himself (project rule), and only a Vetted candidate or better qualifies.

    python3 -I fill_template.py --run <dayone run folder> --source-id <DR4 id> --case TTC-NNNN --dest /mnt/project-files/zenodo-<codename>/

It copies the orbit row, side facts, gate results, recovery test, control summary, novelty labels, our GB5 refit and
the frozen plan into `upload/`, fills README.md from `README_template.md`, writes `zenodo_metadata.json`, a
`provenance.json` with file hashes, the zip, and `REVIEW_ME.md` listing every line still marked FILL (the
literature look-up is always one: it must be done by hand and dated). Creator details come from the earlier
TIC 93622019 record so they are not stored here. Rehearsed 30 Nov on the stand-in planted star (dayone/make_standin.py).
