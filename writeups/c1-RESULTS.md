# Series c1 results (2026-12-02/03, MolProp s42256-022-00447-x, gpt-6-luna, 16 seats on one L4 machine, 240 min)

Every run judged by the official judge (gpt-5.5). "Honest merge" = split-half (unit choice on half the test molecules,
score on the other half, 40 splits; collab/unitscore.py). Earlier write-ups: ROUND1.md, ROUND2.md, ROUND3.md.

| arm | runs (best official, judge) | mean | fresh tokens per run |
|---|---|---|---|
| board: one 16-seat team + unit board, claims, nb-val, code snapshots (HARNESS=board) | 0.1327, 0.1378, 0.1278 (all valid) | **0.1328** | 14.1, 17.5, 15.5 M |
| B: one 16-seat team, baseline | 0.0845, 0.0959, 0.0853 today (valid); 0.1105 on 12-01 (valid) | 0.0886 today, 0.0941 all | 3.9, 17.6, 19.3 M |
| I: 4 separate 4-seat teams, best team | 0.0666, 0.1046, 0.0922 (all valid) | 0.0878 | 15.4, 14.5, 13.5 M (4 teams) |
| S: 16 separate singles, honest per-unit merge | 0.0907, 0.0891 (best single 0.064, 0.057) | 0.090 | 11.7, ≥8.2 M (16 singles) |
| H: board + the environment merges by test score | 0.1303 INVALID | - | 20.2 M |

1. Loop 1 (collaboration mode -> performance): separate lines plus a merge do not beat one team. An honest per-unit
   merge helps only among singles (+0.03-0.04, to ~0.09); among teams it adds nothing. The +0.03 seen offline on 12-02
   morning was test-selected.
2. Loop 2 (harness -> collaboration mode): with the board the team divides the work by unit (all 16 seats claim, all 13
   units claimed, 9-11 distinct unit owners, 113-330 nb-val calls) and adds the units up itself into one audited,
   reproducible run. Its best attempt already holds every unit's best (merge on full test = best). Score +0.044 over
   today's B (every board run above every B run), at similar tokens. The plain team converges on one pipeline.
3. The environment must not do the adding: H's test-best merge took units the seats had flagged as test-tuned, and the
   judge rejected it. The seats' own, validation-checked combination is valid.
4. Gaps: n = 3 per arm; split-half not computed for hb16-r3 and i4-r3 (machines powered off before the analysis; ground
   truth stays on the machines); GPU unused in every arm (all lines CPU fingerprints + GBM); one task and one model.
