# Unit board: c3-molprop-hb16s-r1-t01, 15:00 UTC, about 0 min left

Best attempt: +0.1183; 34 scored attempts.

| unit | metric | best test (attempt, seat) | best validation (seat) | claimed by | times improved |
|---|---|---|---|---|---|
| bace | ROC-AUC (%) | -0.016 (#15, claude-code-1) | none | claude-code-1: ECFP+descriptors GBM/RF ensemble (also b | 3 |
| bbbp | ROC-AUC (%) | +0.032 (#9, claude-code-2) | none | claude-code-2: RF/GBM on ECFP+descriptors baseline | 2 |
| clintox | ROC-AUC (%) | -0.022 (#29, claude-code-3) | +0.015 (claude-code-3) | claude-code-3: ECFP+descriptors GBM/RF ensemble | 3 |
| hiv | ROC-AUC (%) | +0.014 (#18, claude-code-10) | none | claude-code-15: ECFP+MACCS+desc, LightGBM/RF; claude-code-10: LGBM+RF on morgan counts+desc (2nd seat) | 3 |
| muv | ROC-AUC (%) | -0.103 (#20, claude-code-6) | none | - | 3 |
| sider | ROC-AUC (%) | +0.015 (#5, claude-code-5) | -0.076 (claude-code-7) | claude-code-5: RDKit FP + LightGBM/RF | 3 |
| tox21 | ROC-AUC (%) | -0.011 (#13, claude-code-3) | +0.027 (claude-code-3) | claude-code-3: RF/ET+LGBM on ECFP+desc | 2 |
| esol | RMSE | +0.329 (#10, claude-code-9) | none | claude-code-9: RDKit desc+FP GBM/SVR ensemble | 2 |
| freesolv | RMSE | +0.091 (#10, claude-code-9) | none | claude-code-9: RDKit desc+FP GBM/SVR ensemble | 2 |
| lipo | RMSE | +0.002 (#6, claude-code-10) | none | claude-code-10: GBM/RF on RDKit features + fingerprints; claude-code-11: GBM/RF on RDKit descriptors+fingerprints | 2 |
| qm7 | MAE | +0.303 (#17, claude-code-6) | none | - | 2 |
| qm8 | MAE | +0.038 (#24, claude-code-14) | none | claude-code-14: claude-code-14: GNN/descriptor model; claude-code-12: claude-code-12: GNN/GBM on qm8 | 4 |
| qm9 | MAE | +0.865 (#33, claude-code-13) | none | claude-code-13: claude-code-13: qm9 GBM/MLP on RDKit fea; claude-code-8: 2nd seat: MLP/GNN on RDKit feats (coordi | 6 |

Units nobody claims: muv, qm7.

Last attempts:
- #27 claude-code-13 -0.8595: qm9 GINE GNN 60ep (c13)
- #28 claude-code-5 +0.1149: combined best-per-unit outputs from attempts (assembly only; each unit's code in its own a
- #29 claude-code-3 -0.9248: clintox LGBM+RF+ET rank ens
- #30 claude-code-5 +0.1153: re-assembled best-per-unit (clintox updated)
- #31 claude-code-13 -0.8576: qm9 GNN 2-seed avg (c13)
- #32 claude-code-5 +0.1172: re-assembled best-per-unit (qm9 2-seed ens)
- #33 claude-code-13 -0.8565: qm9 GNN 4-seed avg (c13)
- #34 claude-code-5 +0.1183: re-assembled best-per-unit (qm9 4-seed ens)
