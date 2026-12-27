# cpaudit_v6: JARVIS-DFT data set and features

This bundle produced `results/phase06_v1/data/` (the frozen analysis table) and `results/phase06_v1/features/`
(the 270 features), and a first version of the splits. The splits used by every model are those of
`cpaudit_v61`. No target is used and no model is fitted.

## Steps

| Launcher step | `run.py` commands | What it does | Time (8 CPUs) |
|:--|:--|:--|:--|
| `setup` | `selftest` | self-tests of all earlier tools and the data, feature and split tools | 3-5 min |
| `freeze6` | `freeze6` | rebuilds the analysis table from the release; stops unless it equals the audit | about 1 min |
| `features6` | `features6` | Magpie (145), density (3) and CrystalNN (122) features; parallel; checkpoint every 2,000 structures | 15-25 min |
| `splits6` | `splits6` | leave-one-space-group-out (59 groups), leave-one-crystal-system-out (7), polymorph exclusion, MatFold check | 3-5 min |
| `report6` | `report6` | one summary | seconds |
| `all` | the four commands above | | |

In the study, this bundle ran `freeze6` and `features6`, and a first `splits6` and `report6` whose files carry
the suffix `v1` (`phase06_v1/splits/splits_v1.json`, report v1). Earlier outputs are only read.

## Design

* **Freeze.** The pinned release (SHA-256 checked against the audit) is processed with the audit's own
  functions; the step stops unless the row count, the 59 eligible space groups and their sizes equal the audit.
  Rows are ordered by JARVIS id, and every later step uses this order. Formulas such as "NaN" (sodium nitride)
  are kept as text when the table is read back, and floating-point values round-trip exactly.
* **Features** (matminer; Ward et al. 2018): the full Magpie set of Ward et al. (2016) (ElementProperty 132,
  Stoichiometry 6, ValenceOrbital 4, IonProperty 3), DensityFeatures (3) and SiteStatsFingerprint with
  `CrystalNNFingerprint_ops` (122; Zimmermann and Jain 2020). Global symmetry features are left out, because
  their values for a held-out space group never occur in training. Missing values are kept, not imputed.
  Quality checks: missing values, constant columns, featurizer warnings, feature-identical entries.
* **Feature file.** `features/features_v1.npz` (81,884 x 270) is a release asset of this repository, not a
  tracked file. Recomputing it gives small floating-point differences across platforms, and the model steps
  refuse an input whose hash changed (`docs/DATA.md`).
* **Splits** (MatFold protocol; Witman and Schindler 2025): leave one eligible space group out, leave one crystal
  system out, and a polymorph-exclusion variant in which training drops every entry whose reduced formula occurs
  in the held-out group. This version used the JARVIS database labels; `cpaudit_v61` replaced them by the labels
  MatFold computes.

## Running

In Colab, `%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v6.py" <step>`; elsewhere,
`python run.py <command>` from this folder with `paths.drive_root` in `config/phase06.yaml` set.
