# Unit board: c2-cf-hb16-r2-t01, 17:10 UTC, about 0 min left

Best attempt: +0.0257; 385 scored attempts.

| unit | metric | best test (attempt, seat) | best validation (seat) | claimed by | times improved |
|---|---|---|---|---|---|
| german_credit | Counterfactual F1-Score | +0.022 (#3, codex-15) | none | codex-5: Recover semisynthetic outcome rules and ; codex-14: semisynthetic outcome modeling; train su; codex-11: Model synthetic outcome mapping from lat | 2 |
| ist_aspirin | Counterfactual F1-Score | +0.120 (#2, codex-3) | none | codex-7: Model synthetic outcome mechanism using ; codex-3: Direct supervised categorical outcome mo | 2 |
| ist_heparin | Counterfactual F1-Score | +0.126 (#12, codex-3) | none | codex-8: Model semisynthetic response using laten; codex-3: Long-format CatBoost response surface us | 2 |
| twin_mortality | Counterfactual F1-Score | -0.165 (#362, codex-2) | none | codex-4: Validate CatBoost posterior sampling in  | 13 |

Units nobody claims: none.

Last attempts:
- #378 codex-9 +0.0214: Categorical nprevist CatBoost rank with #362 quotas and factual predictions
- #379 codex-4 +0.0219: rsm .60 rank-only transfer under #362, preserving root factual predictions and quintile qu
- #380 codex-4 +0.0257: restore verified #362 best predictions from exact root reproduction
- #381 codex-14 +0.0238: CatBoost gestat feature_weight=.5 under audited #362 model; 13-fold validation transfer ch
- #382 codex-13 +0.0257: Restore audited #362 predictions after shared-output audit found twin mismatch
- #383 codex-8 +0.0229: CatBoost Bernoulli subsample=.95 under exact #362 five-bin rank rule
- #384 codex-4 +0.0257: restore verified best #362 predictions after concurrent evaluation
- #385 codex-8 +0.0257: Restore audited best #362 predictions after private subsample=.95 evaluation
