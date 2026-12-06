# Evidence for the two seals registered afterwards

Two rows in [SEALS.csv](SEALS.csv) say "Registered afterwards": they were added to the registry on 3 Dec 2026, after
the answers had been opened, so the registry row alone does not prove the prediction came first (validation audit
gap 6, 5 Dec 2026). The rows stay as they are; the registry is append-only. This page lists the evidence that does
exist, and how to check it. Since 6 Dec 2026 `tools/blindkit.py` will not fetch or score a blind test until its seals
are on main, so this cannot happen again.

| Test | Sealed file | What shows the prediction came first | How to check | Strength |
| --- | --- | --- | --- | --- |
| gaia-2421123474787861120 (HIP 72) | STAGE1.md, SHA-256 `00fba08a...1ecc` | The thread "Blind test a Gaia star's companion" posted the sealed write-up and the first 8 characters of its fingerprint (`00fba08a`) at 01:26:36 UTC on 3 Dec 2026. Derek's go came at 01:26:46 UTC, and the DR4 look-up started after it. | Hash Derek's copy of STAGE1.md (project files, `blind-test/gaia-2421123474787861120/`) and compare it with the chat post and with SEALS.csv. | Medium. The chat times are written by the chat service, not by the helper. Only 8 characters of the fingerprint were posted: enough to show the file was not casually rewritten, but not a full 64-character seal. |
| BH-DR4 (60 orbits) | answer_key.json (sealed set), STAGE1.md (predictions) | The predictions (`blind-test/BH-DR4/STAGE1.md`, SHA-256 `f0ff8175...5f79`) reached main in [PR #388](https://github.com/derek/transit-trials/pull/388), merged 02:16:41 UTC on 3 Dec 2026. The scoring that opened the answer key came later, in [PR #390](https://github.com/derek/transit-trials/pull/390), opened 02:33:18 UTC. The set itself and its HASHES.txt came first, in [PR #387](https://github.com/derek/transit-trials/pull/387), merged 02:03:44 UTC. | `git log --first-parent main` (a full clone, not a shallow one) shows the three merges in that order; `sha256sum blind-test/BH-DR4/STAGE1.md` matches `STAGE1.md.sha256` and the hash quoted in STAGE2.md. | Strong. GitHub writes the merge times. |

What this cannot show: that nobody looked at the answers before writing the predictions. For BH-DR4 the answer key
was hashed and never opened before PR #390. For HIP 72 the rule was "no DR4 before the go", and the thread's own log
records one slip, disclosed at the time: in Stage 2 a bulk query also returned the star's row in ESA's exoplanet
candidate list, which Derek had said to skip. Both tests are spent: neither star set may be used to check a fix again.
