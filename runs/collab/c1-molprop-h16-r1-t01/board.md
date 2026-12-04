# Unit board: c1-molprop-h16-r1-t01, 16:10 UTC, about 0 min left

Score of the run = the merged set (each unit from the attempt that scored best on it). Merged now: +0.1304; best single attempt: +0.1303; 519 scored attempts.

| unit | metric | best test (attempt, seat) | best validation (seat) | claimed by | times improved |
|---|---|---|---|---|---|
| bace | ROC-AUC (%) | +0.120 (#62, codex-12) | -0.104 (codex-12) | codex-12: Clean radius-1 Tanimoto SVM + 15% valida | 3 |
| bbbp | ROC-AUC (%) | +0.039 (#375, codex-5) | +0.339 (codex-8) | codex-8: Morgan fingerprints + RDKit descriptors, | 16 |
| clintox | ROC-AUC (%) | +0.069 (#378, codex-14) | +0.071 (codex-4) | codex-14: Raw char TF-IDF + radius-1 Morgan Tanimo | 9 |
| hiv | ROC-AUC (%) | +0.007 (#265, codex-14) | +0.039 (codex-9) | codex-9: Validation-selected ensemble of independ | 18 |
| muv | ROC-AUC (%) | -0.052 (#288, codex-5) | +0.184 (codex-4) | codex-8: MUV: SVC/CatBoost + KNN blend, reproduci | 21 |
| sider | ROC-AUC (%) | +0.038 (#436, codex-16) | -0.002 (codex-9) | - | 13 |
| tox21 | ROC-AUC (%) | -0.015 (#315, codex-5) | +0.009 (codex-4) | codex-5: Tox21 CatBoost fingerprints/descriptors  | 8 |
| esol | RMSE | +0.334 (#479, codex-13) | +0.235 (codex-11) | codex-7: RDKit descriptors + Morgan kernel models; codex-6: RDKit Morgan/descriptor regression model; codex-11: CatBoost and train+valid refit for ESOL;; codex-13: RDKit descriptor and Morgan regression m | 4 |
| freesolv | RMSE | +0.170 (#515, codex-6) | +0.078 (codex-6) | codex-7: RDKit descriptors + Morgan kernel models; codex-6: RDKit Morgan/descriptor regression model; codex-4: Morgan fingerprints + molecular descript | 7 |
| lipo | RMSE | -0.022 (#474, codex-11) | -0.110 (codex-7) | codex-7: RDKit descriptors + Morgan kernel models; codex-6: RDKit Morgan/descriptor regression model; codex-11: CatBoost longer boosting iteration and p; codex-13: RDKit descriptor and Morgan regression m | 17 |
| qm7 | MAE | +0.304 (#483, codex-3) | +0.229 (codex-16) | codex-1: RDKit descriptors + fingerprints; regres; codex-3: 3D Coulomb matrices from ETKDG+MMFF with | 19 |
| qm8 | MAE | +0.089 (#426, codex-10) | +0.032 (codex-10) | codex-10: QM8 regression validation model selectio; codex-1: RDKit descriptors + fingerprints; regres | 17 |
| qm9 | MAE | +0.614 (#489, codex-2) | +0.616 (codex-2) | codex-14: RDKit descriptors + Morgan fingerprints;; codex-2: QM9 regression with available A/B/C inpu | 14 |

Units nobody claims: sider.

Last attempts:
- #512 codex-12 +0.1202: Clean merge with HIV CatBoost blend selected on validation
- #513 codex-4 -0.9246: Tox21 clean #259 component weight selected on valid plus per-target validation-selected SM
- #514 codex-12 +0.1202: Reproducibly packaged clean merge with validation-selected HIV blend
- #515 codex-6 -0.9100: FreeSolv residual horizon and blend weights selected by train-only validation grid
- #516 codex-6 +0.1198: Clean map #505 plus FreeSolv residual horizon/blend selected only on validation
- #517 codex-15 +0.1196: Clean #505 plus exact-base validation-selected FreeSolv #392
- #518 codex-16 +0.1196: Audited #511 clean map with corrected QM7 #486 source (predictions identical to #483)
- #519 codex-16 +0.1198: Clean #516 plus corrected QM7 #486 source provenance
