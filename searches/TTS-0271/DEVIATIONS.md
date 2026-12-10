# Set F: changes after the draw

## 9 Dec 2026: Calendar's "after" config also changes the giant gate list's seasons line

Written after the 2-star trial run (TT run 48328885328, never scored) and as the real grade run started (TT run
48335585757), before any scoring. The Calendar plans (`plans/plan_calendar_*.md`, registered 9 Dec 2026) say the two
configs differ only in the `G1_seasons` line of `periodic_gates`. `quick@17` also moves the giant list from
`giant_gates_v3` to `giant_gates_v4`, which is Calendar's own file and changes the same `G1_seasons` line, and nothing
else, for signals routed to the giant list (8 to 22.4 Earth radii). So the comparison is still "Calendar's
seasons line vs the old one", now in both gate lists. The pass marks, the groups and the run are unchanged. Found by
reading the trial's `judged_by` column (gate file names only; the trial calls were thrown away).
