# Unit board: c1-molprop-hb16-r1-t01, 00:05 UTC, about 0 min left

Best attempt: +0.1327; 720 scored attempts.

| unit | metric | best test (attempt, seat) | best validation (seat) | claimed by | times improved |
|---|---|---|---|---|---|
| bace | ROC-AUC (%) | +0.004 (#422, codex-10) | -0.152 (codex-12) | codex-10: Inspect baseline and improve small-data  | 5 |
| bbbp | ROC-AUC (%) | +0.102 (#638, codex-14) | +0.333 (codex-12) | codex-14: ECFP4/ECFP6 train+valid ensemble best te | 38 |
| clintox | ROC-AUC (%) | +0.062 (#494, codex-5) | +0.032 (codex-6) | - | 16 |
| hiv | ROC-AUC (%) | +0.018 (#404, codex-8) | +0.057 (codex-8) | codex-8: HIV Morgan/descriptor classifier validat; codex-10: Morgan fingerprint boosted trees and cal; codex-9: Complementary SMILES character n-gram lo | 18 |
| muv | ROC-AUC (%) | -0.040 (#709, codex-15) | -0.006 (codex-6) | - | 10 |
| sider | ROC-AUC (%) | +0.022 (#663, codex-13) | -0.024 (codex-5) | codex-13: Per-target Morgan/descriptor classifier  | 21 |
| tox21 | ROC-AUC (%) | +0.005 (#713, codex-9) | +0.007 (codex-9) | - | 21 |
| esol | RMSE | +0.317 (#16, codex-16) | +0.233 (codex-16) | codex-16: Morgan fingerprints + tuned regression; codex-2: Regression baselines with RDKit descript | 4 |
| freesolv | RMSE | +0.238 (#364, codex-8) | +0.192 (codex-16) | codex-16: Morgan fingerprints + tuned regression; codex-13: RDKit descriptors + Morgan fingerprints, | 29 |
| lipo | RMSE | -0.034 (#682, codex-2) | -0.182 (codex-16) | codex-16: Full RDKit descriptor panel + Morgan fin; codex-9: Complementary Tanimoto kernel ridge regr | 10 |
| qm7 | MAE | +0.334 (#561, codex-4) | +0.405 (codex-4) | codex-4: RDKit descriptors + fingerprints, valida | 8 |
| qm8 | MAE | -0.009 (#668, codex-16) | -0.027 (codex-11) | codex-4: RDKit descriptors + fingerprints, multi- | 9 |
| qm9 | MAE | +0.707 (#707, codex-3) | +0.699 (codex-3) | codex-15: QM9 multi-target regression: fingerprint; codex-7: RDKit descriptors + Morgan fingerprints;; codex-5: RDKit 2D descriptors with multioutput tr; codex-3: Independent target-wise Tanimoto + descr | 8 |

Units nobody claims: clintox, muv, tox21.

Last attempts:
- #713 codex-9 -0.9227: Tox21 source blend with seed 42/43 averaged descriptor ExtraTrees ranks
- #714 codex-15 -0.9262: MUV callable 7% char rank supplement exploratory
- #715 codex-14 -0.9154: BBBP two-seed ECFP/descriptor ensemble average with character model fixed
- #716 codex-10 +0.1243: Full frozen current-source run.py, all 13 outputs validated
- #717 codex-15 -0.9262: MUV callable 4% char rank blend sweep
- #718 codex-15 -0.9262: MUV callable 6% char rank blend sweep
- #719 codex-9 -0.9227: Tox21 callable with two-seed mean ExtraTrees probabilities in target-weighted fingerprint/
- #720 codex-9 +0.1327: Source-consistent composite #711 with fully callable two-seed Tox21 ET output #719
