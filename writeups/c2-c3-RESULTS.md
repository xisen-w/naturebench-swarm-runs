# Series c2 and c3 results (2026-12-03; 16 seats, 240 min, one L4 machine per run; official judge gpt-5.5)

c2 = the c1 comparison (board vs B) on other tasks, gpt-6-luna. Board on SMLM/CF has no nb-val (no labelled validation
split): board + claims + code snapshots only. c3 = the same comparison on MolProp with claude-sonnet-5-5 Claude Code
seats (official CLAUDE_BASE_PROMPT; it lacks the Codex "use the full time budget" bullet). All runs below are the r1b
reruns or later (the first c2/c3 round died on the client's one-failed-wait bug, see STATE.md 09:10Z).

| task (units) | board | B (plain team) | note |
|---|---|---|---|
| SMLM (4 scenarios) | 0.1341, 0.0289 (valid) | -0.0118, -0.0227 (valid) | board above B on every scenario in both pairs (8/8); r1's size comes mostly from scenario_5_blinking (+0.424 vs -0.022) |
| CF (4 datasets) | 0.0242, 0.0257 (valid) | 0.0266, 0.0256 (valid) | no gain; ceiling: all four runs score exactly the same on german_credit 0.022, ist_aspirin 0.120, ist_heparin 0.126; only twin_mortality moves (-0.161 to -0.171), so CF cannot tell harnesses apart |
| Zeolite (1 unit, control) | 0.1136 (valid; re-judged 12-04 on the disk clone naturebench-2b) | earlier Luna x16 B: -0.0012 valid, 0.128 invalid | very noisy task; n = 1 |
| MolProp, Sonnet (c3) | 0.1183 (valid; split-half merged 0.1147) | 0.0967 (valid; closed itself at 110 min, all said DONE) | n = 1 each; c3 used ~4% of one Claude subscription week |
| MolProp, Luna (c1, for reference) | 0.1327, 0.1378, 0.1278 | 0.0845, 0.0959, 0.0853 | collab/RESULTS.md |

Reading (n = 2 per cell at most): the board's gain holds on MolProp for both models and on SMLM (every scenario); CF is at a
ceiling on three of its four units, so it shows nothing either way.
Open: whether the gain needs many dissimilar units plus a validation tool (MolProp has 13 units and nb-val; SMLM/CF have
4 units and no nb-val) - the split-test follow-up (OPERATOR-NOTES 03:10 EST) would separate board from nb-val.
Tokens per run are in results/summary.tsv (fresh tokens, from the client's episode totals).
Fresh tokens per run (summary.tsv): c2 13.5-37.4 M; the c3 Claude counts (0.7-0.9 M) come from Claude Code usage reports that count cache differently and are not comparable to Codex.
