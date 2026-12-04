# Series c1 after round 3 (2026-12-02 20:10 EST)

| arm | best (judge) | honest single (half) | merge on full test | honest merge (half) | fresh tokens |
|---|---|---|---|---|---|
| B old r2 (12-01) | 0.1105 valid | 0.1102 | 0.1105 | 0.0939 | (b3) |
| B r1 | 0.0845 valid | 0.0808 | 0.0845 | 0.0781 | 3.9 M |
| B r2 | 0.0959 valid | 0.0948 | 0.0959 | 0.0860 | 17.6 M |
| board r1 (HARNESS=board) | 0.1327 valid | 0.1327 | 0.1328 | 0.1183 | 14.1 M |
| board r2 (HARNESS=board) | 0.1378 valid | 0.1356 | 0.1378 | 0.1230 | 17.5 M |
| I r1 / r2 (best of 4 teams) | 0.0666 / 0.1046 valid | 0.0610 / 0.1014 | 0.0889 / 0.1191 | 0.0654 / 0.0936 | 15.4 / 14.5 M |
| S r1 / r2 (best of 16 singles) | 0.0642 / 0.0574 | 0.0582 / 0.0497 | 0.1211 / 0.1095 | 0.0907 / 0.0891 | 11.7 / ≥8.2 M |
| H r1 (board + environment merge) | 0.1303 INVALID | 0.1191 (non-merge) | 0.1304 | 0.1171 | 20.2 M |

- Board teams: 0.1327 and 0.1378, both valid, against 0.0845 / 0.0959 / 0.1105 for the plain 16-seat team (mean 0.097),
  at similar fresh tokens (14-17.5 M against 3.9-17.6 M). Their best attempt already holds every unit's best (merge on
  full test = best): the team divided by unit and combined the units itself, with reproduction checks.
- Division of work: claims by all 16 seats on all 13 units (121 and 316 claims), 9-11 distinct unit owners at the end,
  113 and 330 nb-val calls. The plain team converges on one pipeline (merge = best, 1 line).
- Loop 1 (collaboration mode -> performance): separate lines + merge do not beat a team; honest merge helps only among
  singles (+0.03-0.04, to ~0.09). Loop 2 (harness -> collaboration mode): the board makes one team work by unit and
  add the units up, and that team scores highest; letting the environment do the adding (H) was invalid.
- Round 4 running: b16-r3 (nb2), hb16-r3 (nb3), i4-r3 (nb4), ends ~04:20 EST 12-03; then nb-c1-poweroff.
