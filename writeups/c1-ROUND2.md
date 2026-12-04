# Series c1 after round 2 (2026-12-02 16:10 EST)

| arm | best | best non-merge | honest single (half) | merge on full test | honest merge (half) | honest gain | fresh tokens |
|---|---|---|---|---|---|---|---|
| B r1 (today, valid) | 0.0845 | 0.0845 | 0.0808 | 0.0845 | 0.0781 | -0.0027 ± 0.0032 | 3.9 M |
| B old r2 (12-01, valid) | 0.1105 | 0.1105 | 0.1102 | 0.1105 | 0.0939 | -0.0163 ± 0.0219 | (b3) |
| I r1 (4/4 valid) | 0.0666 | 0.0666 | 0.0610 | 0.0889 | 0.0654 | +0.0043 ± 0.0121 | 15.4 M |
| I r2 (4/4 valid) | 0.1046 | 0.1046 | 0.1014 | 0.1191 | 0.0936 | -0.0078 ± 0.0107 | 14.5 M |
| S r1 (14/16 valid) | 0.0642 | 0.0642 | 0.0582 | 0.1211 | 0.0907 | +0.0325 ± 0.0110 | 11.7 M |
| S r2 | 0.0574 | 0.0574 | 0.0497 | 0.1095 | 0.0891 | +0.0394 ± 0.0118 | ≥8.2 M |
| H r1 (INVALID) | 0.1303 | 0.1198 | 0.1191 | 0.1304 | 0.1171 | -0.0020 ± 0.0095 | 20.2 M |

- The 16-seat team itself varies a lot between runs (0.0845 today, 0.1105 on 12-01). With n = 2 the arms overlap:
  16 singles merged honestly give 0.089-0.091 both times (stable), the best of 4 teams 0.067/0.105, one team 0.085/0.11.
- Merging only gains honestly among singles (+0.03-0.04). Among teams (I, B, H) it adds nothing honestly.
- Today's B used 3.9 M fresh tokens, far fewer than the separate arms (12-15 M) and H (20 M): it evaluated first at 2.5 h.
- Running: hb16-r1 (nb2, board without merge), b16-r2 (nb3), hb16-r2 (nb4). Both board teams submit per-unit
  attempts (228/233 cover one unit) and are building an integrated, audited full run themselves.
