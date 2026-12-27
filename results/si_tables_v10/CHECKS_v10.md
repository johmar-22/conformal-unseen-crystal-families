# Checks behind the revised text (v10)

## bandgap: groups with repeat-1 CV+ coverage < 0.80 (phase07 unitsB bandgap_primary_r1_o*.csv)
* P4/nmm: CV+ 0.780; normalized CV+ 0.888; CQR 0.792; group-weighted CV+ 0.888; lifted to >= 0.85 by normalized True, CQR False, group-weighted True
* P4mm: CV+ 0.781; normalized CV+ 0.878; CQR 0.846; group-weighted CV+ 0.839; lifted to >= 0.85 by normalized True, CQR False, group-weighted False
* groups below 0.85 (31 groups, repeat 1): {'cvplus': 5, 'ncvplus': 0, 'cqr_cvplus': 4, 'cvplus_gw': 1}
* P4/nmm, mean over repeats (as in Fig. 5c, d): CV+ 0.784; normalized CV+ 0.882; CQR 0.792; group-weighted CV+ 0.872
* P4mm, mean over repeats (as in Fig. 5c, d): CV+ 0.789; normalized CV+ 0.873; CQR 0.846; group-weighted CV+ 0.839
## formation: groups with repeat-1 CV+ coverage < 0.80 (phase07 unitsB formation_primary_r1_o*.csv)
* F-43m: CV+ 0.590; normalized CV+ 0.632; CQR 0.586; group-weighted CV+ 0.581; lifted to >= 0.85 by normalized False, CQR False, group-weighted False
* Pm: CV+ 0.680; normalized CV+ 0.687; CQR 0.686; group-weighted CV+ 0.662; lifted to >= 0.85 by normalized False, CQR False, group-weighted False
* P-6m2: CV+ 0.771; normalized CV+ 0.815; CQR 0.849; group-weighted CV+ 0.752; lifted to >= 0.85 by normalized False, CQR False, group-weighted False
* groups below 0.85 (59 groups, repeat 1): {'cvplus': 4, 'ncvplus': 5, 'cqr_cvplus': 3, 'cvplus_gw': 6}
* F-43m, mean over repeats (as in Fig. 5c, d): CV+ 0.582; normalized CV+ 0.619; CQR 0.586; group-weighted CV+ 0.579
* Pm, mean over repeats (as in Fig. 5c, d): CV+ 0.704; normalized CV+ 0.704; CQR 0.686; group-weighted CV+ 0.691
* P-6m2, mean over repeats (as in Fig. 5c, d): CV+ 0.771; normalized CV+ 0.811; CQR 0.849; group-weighted CV+ 0.750
## Few-shot budget m* (one per composition, split; phase5_mstar.csv, phase5_summary.csv)
* exact exchangeable P(coverage < 0.80) at m = 9: Beta(9, 1) cdf(0.80) = 0.1342
* exact exchangeable P(coverage < 0.80) at m = 10: Beta(10, 1) cdf(0.80) = 0.1074
* exact exchangeable P(coverage < 0.80) at m = 20: Beta(19, 2) cdf(0.80) = 0.0692
* exact exchangeable P(coverage < 0.80) at m = 30: Beta(28, 3) cdf(0.80) = 0.0442
* m* counts: {9.0: 1, 10.0: 2, 20.0: 10, 30.0: 1}
* m* = 10: P63/mmc (l2o) formation: mean coverage 0.913, P(cov<0.80) 0.098 over 500 draws (Monte Carlo SE 0.013)
* m* = 10: Ia-3 (loso) bandgap: mean coverage 0.916, P(cov<0.80) 0.094 over 500 draws (Monte Carlo SE 0.013)
* m* = 9: Fd-3m (loso) formation: mean coverage 0.912, P(cov<0.80) 0.100 over 500 draws (Monte Carlo SE 0.013)
* composition groups left unlabelled at m = 40: 12 to 24
## Fig. 2e-g (phase02 post1 cluster_mondrian_by_run.csv, alpha = 0.10)
* bandgap C2/m: 2 of 25 splits with an infinite interval (coverage in those splits 1.000 to 1.000); excluded from the width ratio of panel g
* bandgap Fd-3m: 9 of 25 splits with an infinite interval (coverage in those splits 1.000 to 1.000); excluded from the width ratio of panel g
* formation C2/m: 2 of 25 splits with an infinite interval (coverage in those splits 1.000 to 1.000); excluded from the width ratio of panel g
* formation Fd-3m: 9 of 25 splits with an infinite interval (coverage in those splits 1.000 to 1.000); excluded from the width ratio of panel g
## Hierarchical jackknife+ (phase08 hjplus/<target>_hj_o*.csv)
* formation: 10 outer folds (repeat 1); leave-one-group-out models per fold K = 53 to 54; rare-group rows in every model: 6687
* bandgap: 10 outer folds (repeat 1); leave-one-group-out models per fold K = 27 to 28; rare-group rows in every model: 6573
## Fd-3m band-gap MAE
* all 393 structures (phase2_loso_all.csv): 0.650 eV; the 373 structures left unlabelled at m = 20, mean over draws (phase5_summary.csv mae_raw): 0.653 eV; after subtracting the estimated offset: 0.351 eV
## Detection rules (phase04 phase4_decisions.json; phase08 phase6_decisions_v8.json)
* NOMAD bandgap: best distance AUROC 0.434; minus width 0.354 (95% CI 0.295 to 0.417); H4 supported False; every score < 0.70 (G4) True
* NOMAD formation: best distance AUROC 0.429; minus width 0.347 (95% CI 0.295 to 0.413); H4 supported False; every score < 0.70 (G4) True
* JARVIS-DFT formation: best distance (knn) AUROC 0.664; minus width 0.098 (95% CI -0.126 to 0.252); supported False; every score < 0.70 False
* JARVIS-DFT bandgap: best distance (knn) AUROC 0.559; minus width -0.033 (95% CI -0.103 to 0.009); supported False; every score < 0.70 False
## Held-out space groups: same models without Fd-3m in calibration vs refit without Fd-3m (CV+)
* bandgap C2/m: MAE 0.378 -> 0.173 after refitting; coverage 0.997 (with Fd-3m), 0.878 (calibration without Fd-3m), 0.994 (refit)
* bandgap Pna21: MAE 0.118 -> 0.108 after refitting; coverage 1.000 (with Fd-3m), 1.000 (calibration without Fd-3m), 1.000 (refit)
* bandgap R-3c: MAE 0.394 -> 0.241 after refitting; coverage 0.974 (with Fd-3m), 0.731 (calibration without Fd-3m), 0.954 (refit)
* bandgap P63/mmc: MAE 0.256 -> 0.442 after refitting; coverage 0.957 (with Fd-3m), 0.957 (calibration without Fd-3m), 0.330 (refit)
* bandgap Ia-3: MAE 0.261 -> 0.094 after refitting; coverage 0.992 (with Fd-3m), 0.979 (calibration without Fd-3m), 0.987 (refit)
* formation C2/m: MAE 0.100 -> 0.059 after refitting; coverage 0.997 (with Fd-3m), 0.758 (calibration without Fd-3m), 0.997 (refit)
* formation Pna21: MAE 0.036 -> 0.032 after refitting; coverage 1.000 (with Fd-3m), 1.000 (calibration without Fd-3m), 1.000 (refit)
* formation R-3c: MAE 0.057 -> 0.056 after refitting; coverage 1.000 (with Fd-3m), 0.997 (calibration without Fd-3m), 1.000 (refit)
* formation P63/mmc: MAE 0.096 -> 0.115 after refitting; coverage 0.915 (with Fd-3m), 0.821 (calibration without Fd-3m), 0.299 (refit)
* formation Ia-3: MAE 0.042 -> 0.041 after refitting; coverage 0.994 (with Fd-3m), 0.939 (calibration without Fd-3m), 0.996 (refit)
