# cpaudit_v2: NOMAD 2018 de-duplication, unseen space group (Regime B), covariate-shift checks

This bundle produced `results/phase02_v1/`: the final NOMAD data set (2,343 structures), the exploratory checks
on the Regime A outputs, the leave-one-space-group-out results and the covariate-shift diagnostics (paper
Sections 2.1, 3.1-3.3; Figs. 2e-g, 3, 4, S1, S2; Supplementary Tables S3-S5).

## Steps

| Launcher step | `run.py` commands | What it does | Time (8 CPUs) |
|:--|:--|:--|:--|
| `setup` | `selftest`, `integrity`, `prereg` | self-tests; structure-based de-duplication and integrity report; decision-rule file | 5-10 min |
| `post1` | `post1` | exploratory checks on the saved Regime A outputs (no refitting) | 5-15 min |
| `overlap` | `overlap` | covariate-shift diagnostics; must run before `phase2` | about 5 min |
| `phase2 bandgap` | `phase2 --targets bandgap` | nested leave-one-space-group-out (6 hold-outs) and leave-two-out (5), band gap | 7-9 h |
| `phase2 formation` | `phase2 --targets formation` | the same for the formation energy | 9-11 h |
| `report2` | `report2` | tables, decisions, figure | about 1 min |

`phase2` without a target runs both. Every unit and every tuning trial is saved when it ends, so an interrupted
step resumes when it is run again.

## Inputs (read only)

`soap_features_corrected_v2.npz`, `results/phase01_v1/` and the NOMAD geometry files
(`train/<id>/geometry.xyz` from the Sutton et al. repository; read from `<drive_root>/train/` if present,
otherwise downloaded once per session to local disk).

## Outputs

```
phase02_v1/
  phase0/   environment.json, dedup_v2.json, dedup_table_v2.csv, integrity_report_v2.json,
            PREREGISTRATION_phase2.md / .json, DEVIATIONS.json (only if a change was allowed)
  post1/    POST1_SUMMARY.md, dedup_sensitivity_*.csv, cluster_mondrian_*.csv, fd3m_subfamily_phase1.csv
  overlap/  overlap_diagnostics.csv, overlap_decision.json, overlap_weights.npz
  hpo/      hp_<target>_loso<sg>.json and per-trial logs (nested, space-group inner folds)
  loso/     <target>_loso<sg>.csv / .npz / _calcomp.csv / _grouplevel.csv, <target>_l2o<sg>.csv / .npz
  report/   PHASE2_SUMMARY.md, phase2_*.csv, phase2_decisions.json, fig_phase2_loso_coverage.png / .pdf
```

`loso` stands for leave one space group out and `l2o` for leave two out (Fd-3m and one other); `<sg>` is the
space-group number of the held-out group.

## Method

* **De-duplication.** The input structures are compared directly (pymatgen `StructureMatcher` on the Vegard
  geometry files; ltol 0.001, stol 0.001, angle_tol 0.05), independent of cell setting and atom order. Entries with
  the same input structure and both targets within 0.002 eV(/atom) count as one record. Result
  (`phase0/integrity_report_v2.json`): 55 clusters of identical inputs (120 entries); 47 clusters reduced to one
  record, removing 57 entries; 8 clusters (16 entries) whose targets differ more are kept, flagged as conflicting
  records, and every coverage is also reported without them. 2,343 structures remain. The 9 entries removed by
  `cpaudit_v1` are a subset of the 57.
* **Exploratory checks (`post1`).** Effect of the de-duplication on Regime A; Mondrian calibration with one
  structure per composition group; the two Fd-3m cell settings in Regime A. Not covered by a decision rule.
* **Regime B.** Nested leave-one-space-group-out: hyperparameters tuned with Optuna TPE (15 trials) on
  leave-one-space-group-out inner folds over the five training space groups. Intervals: CV+ with space-group
  folds (Barber et al. 2021); normalized and CQR scores nested inside CV+ (Gupta, Kuchibhotla and Ramdas 2022;
  Romano et al. 2019; distance-based scale as in Hu et al. 2022); in-distribution random-fold CV+ as a contrast;
  calibration without the Fd-3m fold (no refit); leave-two-out refit without Fd-3m; group-level interval with
  K = 5 calibration families (Dunn, Wasserman and Ramdas 2023).
* **Covariate shift.** Domain-classifier AUROC, Kish effective sample size and the weight of the test point.
  Weighted CV+ (Tibshirani et al. 2019; Prinster et al. 2022) was to be run only where the overlap gate in the
  decision-rule file passed; it failed for all six space groups.
* **Decision rules.** In `phase0/PREREGISTRATION_phase2.md`: P2.1 and H2 (paper H5), G3 (paper H4), the overlap
  gate, and the descriptive Task 2.3 (Fd-3m cell settings in Regime B); see Supplementary Table S14c.

## Running

As for `cpaudit_v1`: in Colab,
`%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v2.py" <step>`; elsewhere,
`python run.py <command>` from this folder with `paths.drive_root` in `config/phase02.yaml` set. The joblib
("loky") message "A worker stopped" is a memory guard and does not affect results.
