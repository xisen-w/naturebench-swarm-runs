# Series c1, round 1 (2026-12-02, MolProp, gpt-6-luna, 16 seats per machine, 240 min)

Split-half = each unit's attempt chosen on half A of the test molecules, scored on half B, and the reverse, 40 random
splits (collab/unitscore.py). "Non-merge" leaves out the environment's merges and every attempt whose note says merge.
Files: collab/results/arms/*.json (ref-b3-* = the 12-01 baseline run, same goal text except the eval token).

| arm | official best | best non-merge attempt | honest single (half) | merge on full test | honest merge (half) | honest merge gain |
|---|---|---|---|---|---|---|
| H r1 (team 16 + harness) | 0.1303 | 0.1198 | 0.1191 | 0.1304 | 0.1171 | -0.0020 ± 0.0095 |
| B old r2 (team 16, 12-01) | 0.1105 | 0.1105 | 0.1102 | 0.1105 | 0.0939 | -0.0163 ± 0.0219 |
| I r1 (4 teams of 4) | 0.0666 | 0.0666 | 0.0610 | 0.0889 | 0.0654 | +0.0043 ± 0.0121 |
| S r1 (16 singles) | 0.0642 | 0.0642 | 0.0582 | 0.1211 | 0.0907 | +0.0325 ± 0.0110 |

Reading:
1. Splitting 16 seats into separate lines makes each line much weaker (best 0.064-0.067 against 0.11-0.12 for one
   team). An honest per-unit merge recovers part of it only for 16 singles (0.091), still below one team. Separate lines
   and a merge do not beat one team at 16 seats here. The offline cross-run gain (Luna 0.1105 -> 0.1405) was test-selected
   and merged strong 16-seat runs.
2. With the harness, the team split the work by unit (all 13 units claimed, 11 distinct unit owners at 13:31Z). Its
   attempts differ by unit (merge on full test 0.1304 against best attempt 0.1198), where B's best attempt already held
   every unit's best (merge = best). Best individual attempt 0.1198 against 0.1105 (n = 1 each, different days).
3. H's official 0.1303 includes +0.0105 from per-unit selection on the test set that the split-half does not confirm
   (honest merge gain -0.002). The selection is allowed (rule 4), but it is not real generalisation.
4. Open: same-day B (b16-r1 running on nb4, b16-r2 queued on nb3) and H replicates (h16-r2 nb2, h16-r3 nb4). Judge
   verdicts of H r1 and S r1 pending. Tokens per arm after collect.py has judged all runs.
5. Gap: H's envd did not merge 13:32-14:56Z (fixed; see STATE.md). GPU 0% on all arms: every line used CPU fingerprints + GBM.

## Judge (12-02 15:00 EST): H r1 INVALID
gpt-5.5 judge on the best attempt (the environment merge of 15:56Z, 0.1303): invalid. The merge took each unit from
its test-best attempt, including MUV #288 (KNN weight selected on the test set) and Tox21 #315 (test-swept), which the
seats had themselves flagged and left out of their own "clean" merges (codex-12 #395, 0.1183, validation-selected).
So the environment's merge overrode the team's validity judgement. I r1: 4/4 valid. S r1: 14 valid, 2 invalid (t04, t15).
Consequence: h16-r2 stopped at 18 min (ABORTED), h16-r3 dropped; revised harness HARNESS=board (same board, claims,
nb-val, code snapshots; the environment never merges, submits or installs). hb16-r1 on nb2 from 20:05Z, hb16-r2 on nb4
after b16-r1.
