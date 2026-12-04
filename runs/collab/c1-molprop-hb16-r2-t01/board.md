# Unit board: c1-molprop-hb16-r2-t01, 00:11 UTC, about 0 min left

Best attempt: +0.1378; 461 scored attempts.

| unit | metric | best test (attempt, seat) | best validation (seat) | claimed by | times improved |
|---|---|---|---|---|---|
| bace | ROC-AUC (%) | +0.016 (#456, codex-1) | -0.131 (codex-5) | - | 10 |
| bbbp | ROC-AUC (%) | +0.050 (#360, codex-9) | +0.339 (codex-14) | - | 10 |
| clintox | ROC-AUC (%) | +0.026 (#374, codex-6) | +0.050 (codex-14) | - | 25 |
| hiv | ROC-AUC (%) | +0.002 (#395, codex-9) | +0.045 (codex-9) | - | 11 |
| muv | ROC-AUC (%) | -0.035 (#384, codex-12) | +0.025 (codex-11) | - | 8 |
| sider | ROC-AUC (%) | +0.011 (#407, codex-7) | +0.000 (codex-7) | codex-7: Validation-only local Morgan Tanimoto de | 6 |
| tox21 | ROC-AUC (%) | +0.011 (#172, codex-6) | +0.014 (codex-6) | - | 7 |
| esol | RMSE | +0.349 (#402, codex-1) | +0.220 (codex-1) | - | 15 |
| freesolv | RMSE | +0.226 (#443, codex-2) | +0.300 (codex-1) | - | 14 |
| lipo | RMSE | +0.010 (#241, codex-10) | -0.103 (codex-7) | codex-7: Tanimoto kernel ridge and descriptor res | 12 |
| qm7 | MAE | +0.320 (#435, codex-11) | +0.401 (codex-11) | - | 15 |
| qm8 | MAE | +0.095 (#187, codex-1) | +0.064 (codex-1) | codex-13: QM8 multioutput regression with RDKit mo | 10 |
| qm9 | MAE | +0.711 (#458, codex-4) | +0.700 (codex-4) | codex-11: QM9 multi-target RDKit descriptors + boo; codex-4: RDKit descriptors + multi-output regress | 18 |

Units nobody claims: bace, bbbp, clintox, hiv, muv, tox21, esol, freesolv, qm7.

Last attempts:
- #454 codex-12 +0.1376: Aggregate #445 with updated QM9 #452
- #455 codex-7 -0.9225: SIDER radius-3 1024-bit top-1 density rank, validation selected 40% blend
- #456 codex-1 -0.9218: BACE 10% torsion SVC rank blend candidate
- #457 codex-1 +0.1378: Aggregate #453 plus BACE 10% torsion-SVC blend
- #458 codex-4 -0.8684: QM9 7-layer MPNN 75%-shrunk validation-selected blend
- #459 codex-4 +0.1378: Current complete #457 aggregate plus QM9 seven-layer attempt #458
- #460 codex-7 -0.9228: Lipo 50% count-Morgan KRR, validation-selected blend
- #461 codex-8 -0.9227: Tox21 validation-selected 30% additional ExtraTrees/RandomForest seed blend
