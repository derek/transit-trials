# Deviations from the pre-registration

Each entry: date, what changed, why, and how the result is reported. Entries written after the draw cannot
have been influenced by any result: no star of the sample had been run when these were written.

## 1. Giant-sized signals are judged by the giant-planet gates (28 Nov 2026, after the draw, before any run)

**What.** The pre-registration names `periodic_gates_v6` as the cheap gates. On the frozen commit the method has a
second set, `giant_gates_v1` ("current for giant-sized repeating dips (8-22.4 Earth radii if on the target) from
2026-11-27; a signal is judged by one set or the other by its size, never both"). The toolkit does not pick the set
itself; each search script does. The run script now does what that file says: the size from `G3_size` under
`periodic_gates_v6` decides, and a signal of 8-22.4 Earth radii is judged by `giant_gates_v1` instead.

**Why.** Without it every confirmed hot Jupiter in the sample would be ruled out by the small-planet size limit,
which is not how the project judges such a signal today. This was noticed while writing the run script, before
any star was run.

**Reported both ways.** The main result uses the size rule. `RESULTS.md` also gives the result "as literally
pre-registered" (`periodic_gates_v6` for every size).

## 2. One drawn star had been used by another answer key (28 Nov 2026, after the draw, before any run)

**What.** A search of the whole repository for the 40 drawn TIC numbers found TIC 361343239 in
`searches/TTS-0054/data/answer_key.jsonl`, the 120-star answer key on which `giant_gates_v1` was scored once
(27 Nov). The exclusion list in the pre-registration missed that folder because its stars have no verdict rows.

Other hits were checked and are not uses of a star's planet or false-positive label: `searches/TTS-0005/data/toi_used.csv`
(a full copy of the TOI list kept for the "already known" check; every TOI is in it), catalogue lists of eclipsing
binaries in `searches/TTS-0001/data/` (TIC 423275733, 31858843, 14614418, 55092869), search samples that happened
to include the star (TIC 4646810 in `cases/TTC-0012` and as a host for planted fakes in `searches/TTS-0028`,
TIC 7624182 and 88114177 in upside-down runs of `searches/TTS-0005` and `searches/TTS-0030`, TIC 365389353 in
`searches/TTS-0014`). The upside-down runs set the search's detection cutoff, a gate this test leaves out.

**Reported both ways.** The star stays in the sample (the draw is not edited by hand). `RESULTS.md` also gives
the result without it.
