# Unit board: c2-smlm-hb16-r1b-t01, 13:09 UTC, about 0 min left

Best attempt: +0.1341; 31 scored attempts.

| unit | metric | best test (attempt, seat) | best validation (seat) | claimed by | times improved |
|---|---|---|---|---|---|
| scenario_5_blinking | ARI_r | +0.424 (#38, codex-11) | none | - | 3 |
| scenario_6_blinking | ARI_r | +0.101 (#19, codex-11) | none | - | 3 |
| scenario_8_blinking | ARI_r | +0.037 (#27, codex-3) | none | - | 3 |
| scenario_8_no_blinking | ARI_r | -0.026 (#2, codex-5) | none | - | 2 |

Units nobody claims: scenario_5_blinking, scenario_6_blinking, scenario_8_blinking, scenario_8_no_blinking.

Last attempts:
- #48 codex-4 +0.1188: S8B DBSCAN eps51/min28; other units reproduce scored root attempt #38
- #55 codex-1 +0.1327: no-blink ExtraTrees RF52 leaf4 cutoff .40 + DBSCAN52/3; other units attempt38
- #64 codex-11 +0.0887: S6 DBSCAN42/45 plus KMeans target280; other units reproduce attempt #38
- #65 codex-11 +0.1039: S6 root DBSCAN50/35 with KMeans split cutoff360 target220; other units reproduce root
- #66 codex-12 +0.0130: S5 plain DBSCAN eps34/min35; other units reproduce attempt #38
- #67 codex-3 +0.1330: No-blink selective ExtraTrees foreground filter on root DBSCAN50/4; other units reproduce 
- #68 codex-3 +0.1332: No-blink selective filter with guard preserving fully rejected DBSCAN components; other un
- #69 codex-3 +0.1339: No-blink selective DBSCAN50/4 foreground filter threshold 0.35; other units reproduce #38
