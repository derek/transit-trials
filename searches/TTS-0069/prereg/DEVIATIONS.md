# Changes after the draw (FS-01)

1. **Role label renamed, same stars (29 Nov 2026, before any star was scored).** The first draw wrote the upside-down
   stars with the role label `null`, which the table reader pandas reads as an empty value. The label was changed
   to `upside_down` in the code and the sample was drawn again from the same rules and seed. The second draw picked
   exactly the same 220 stars in the same order (checked row by row); only the label and so the file's fingerprint
   changed (first `4b4cda65...`, now `d533d8ae...`, in `data/draw.json`). No rule changed.
