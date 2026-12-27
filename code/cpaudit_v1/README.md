# cpaudit_v1: NOMAD 2018 in distribution (Regime A)

This bundle produced `results/phase01_v1/`: the in-distribution results on NOMAD 2018 (paper Section 3.1,
Fig. 2a-d, Supplementary Table S2) and the first decision-rule file.

## Steps

| Launcher step | `run.py` commands | What it does | Time (8 CPUs) |
|:--|:--|:--|:--|
| `setup` | `selftest`, `phase0`, `prereg` | self-tests; data freeze and integrity checks; decision-rule file | 5-10 min |
| `phase1` | `phase1` | all 25 splits, both targets; `--repeats 0-4` runs a subset | about 19 h |
| `report` | `report` | tables, decision on the primary endpoint, figure | about 1 min |

`phase1` resumes where it stopped: each finished (split, target) unit and each tuning trial is saved when it
ends. `phase1` refuses to run without the decision-rule file, and refuses a changed configuration unless
`--allow-deviation` is given, which logs the change.

## Inputs (read only)

* `soap_features_corrected_v2.npz`: NOMAD SOAP features (release asset; recipe in `code/nomad_soap/`).
* `phase01_v1/inputs/train.csv`: NOMAD 2018 training set (`tools/fetch_inputs.py`).
* Optional: `data_prep_v5.npz`, `duplicate_entries_v7.csv` and `figstyle.py` from the analysis that preceded this
  study (row-alignment check, duplicate cross-check, figure style). They are not part of this repository; without
  them the checks are skipped and the figure uses matplotlib defaults.

## Outputs

```
phase01_v1/
  inputs/train.csv                     downloaded once from the Sutton et al. repository
  phase0/freeze_manifest_v7.json       SHA-256 of every file in the folder at the start
  phase0/integrity_report.json         split, alignment, duplicate and group checks
  phase0/environment.json              package versions, CPUs, memory
  phase0/PREREGISTRATION.md / .json    decision-rule file: hypotheses, endpoint, thresholds, hashes
  splits/split_XX.npz, _sizes.csv      NOMAD ids of every partition of every split
  hpo/hp_<target>_splitXX.json         tuned hyperparameters and the per-trial log
  runs/rXX_<target>_<tag>.csv / .npz   per-split metrics, all intervals and predictions
  report/PHASE1_SUMMARY.md             tables, endpoint decision, tuning sensitivity
  report/phase1_summary.csv            aggregated over splits
  report/fig_phase1_lattice_coverage   .png (600 dpi) and .pdf
```

## Method

* **Data.** Exact duplicates (identical tabular record and identical SOAP vector) were reduced to one entry,
  keeping the lowest NOMAD id. The run found 9 duplicate pairs and kept 2,391 structures
  (`phase0/integrity_report.json`). This is the set used for Regime A in the paper. The stricter, structure-based
  de-duplication of `cpaudit_v2` (2,343 structures) came later and changed Regime A coverage by at most 0.020
  (Supplementary Material, deviation 1).
* **Unit of exchangeability.** The composition group: space group with the Al and Ga fractions rounded to 0.1
  (366 groups).
* **Splits.** 25 independent outer splits (`StratifiedGroupKFold`, test fold 20%), grouped by composition and
  stratified by space group. Inside each training pool, a 25% calibration set and the CV+ folds are also grouped
  by composition. The code asserts for every split that no composition group lies on both sides of any boundary.
* **Model.** LightGBM, L2 objective, `max_bin = 63`, bagging with `bagging_freq = 1`, search space of
  Supplementary Table S1a. Tuning: Optuna TPE, 25 trials, MAE, 5-fold grouped cross-validation on the
  proper-training set of split 0 only. The refit uses the mean best iteration of the selected trial. Splits 1 and
  2 were also tuned on their own data (`tag = hpo_own`) to measure the sensitivity to tuning (Table S2c).
* **Interval methods**, all from the same fits:

| Code name | Method | Reference |
|:--|:--|:--|
| `cvplus_random` | CV+, 5 composition-grouped random folds | Barber et al., Ann. Stat. 2021 |
| `cvplus_lattice` | CV+, one fold per space group (the space-group-fold reference) | same |
| `split_global` | split conformal, one quantile | Lei et al., JASA 2018 |
| `split_mondrian` | split conformal, one quantile per space group | Vovk, Mach. Learn. 2013 |
| `split_normalized_knn` | split conformal, scores scaled by a kNN distance in PCA-50 SOAP space | Papadopoulos et al., JAIR 2011 |
| `cqr` | conformalized quantile regression | Romano et al., NeurIPS 2019 |

* **Metrics** per split, method, α (0.05, 0.10, 0.20) and space group, and for the two Fd-3m cell settings
  (γ ≈ 30°: 247 entries; γ ≈ 120°: 146 entries): coverage with a Clopper-Pearson interval; mean and median width
  and the share of infinite intervals; interval score; MAE; Spearman correlation of width and |error|; the number
  of test and calibration composition groups; for split methods, the probability that a valid procedure falls
  below the nominal level on that split (Beta-binomial).
* **Decision rules.** `prereg` writes the hypotheses, the primary endpoint (mean Fd-3m coverage under
  `cvplus_random` at α = 0.10) and the thresholds before any result exists. Rule-file names H1a and H1b are H1 and
  H2 of the paper (Supplementary Table S14c); H1c is a descriptive comparison with the space-group-fold reference.

## Self-tests

`selftest` needs no data. Split, Mondrian, normalized and CQR coverage equal the finite-sample value k/(n + 1) in
simulation; CV+ matches the definition of Barber et al. by brute force; split, normalized and Mondrian intervals
are identical to crepes 0.9.1; CV+ intervals are identical to MAPIE 0.8.6 (`plus`).

## Running

In the study the steps ran in Google Colab through the launcher in `code/bundles/`:

```python
from google.colab import drive; drive.mount("/content/drive")
%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v1.py" setup
```

The launcher unpacks the bundle to local disk (`CPAUDIT_DEST`, default `/content`), installs missing packages and
runs the `run.py` commands of the step. Elsewhere, run the commands from this folder with `paths.drive_root` in
`config/phase01.yaml` pointing to a folder that holds the inputs, for example `python run.py selftest`.
LightGBM runs on the CPU (`lgbm.device: cpu`).

## Reading the numbers

* Structures in one composition group are correlated. Per split, the effective test size of a space group is
  about 10-13 groups, not about 75 structures; read coverage together with `n_test_comp_groups`.
* The guarantee is marginal over random group assignments. With about 12 calibration groups per space group, one
  split can be far from nominal; the distribution over the 25 splits is what the paper reports.
* `cvplus_lattice` is not a valid in-distribution design. It is kept to show, on identical data, how much
  over-coverage comes from space-group-fold calibration.
