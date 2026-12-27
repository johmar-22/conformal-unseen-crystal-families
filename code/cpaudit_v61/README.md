# cpaudit_v61: JARVIS-DFT splits under MatFold's labels

This bundle produced the splits used by every JARVIS-DFT model: `results/phase06_v1/splits/` (files with the
suffix `v2`), `results/phase06_v1/splits_matfold/` and the report (v2 files) (Supplementary Table S9c). No target
is used and no model is fitted.

## Steps

| Launcher step | `run.py` commands | What it does | Time (8 CPUs) |
|:--|:--|:--|:--|
| `setup` | `selftest` | self-tests of all earlier tools and the data, feature and split tools | 3-5 min |
| `freeze6` | `freeze6` | as in `cpaudit_v6` | about 1 min |
| `features6` | `features6` | as in `cpaudit_v6` | 15-25 min |
| `splits6` | `splits6` | leave-one-space-group-out (59) and leave-one-crystal-system-out (7) under MatFold labels (primary) and JARVIS labels (sensitivity); polymorph exclusion | 5-8 min |
| `matfold6` | `matfold6` | MatFold itself on all 81,884 structures; its labels and leave-one-out splits must equal ours row by row | about 10 min |
| `report6` | `report6` | one summary | seconds |
| `all` | the five commands above | | |

In the study, this bundle ran `splits6`, `matfold6` and `report6`; the data table and the features are those of
`cpaudit_v6`.

## Design

* **Labels.** Space groups are re-detected from each structure with pymatgen's `SpacegroupAnalyzer`
  (symprec = 0.1), exactly as MatFold does; these are the primary labels. The JARVIS database labels are a
  sensitivity analysis: 2.2% of the entries change space group, mostly P1, Pm, P2/m and Cm; the per-group overlap
  of the held-out sets has a median Jaccard index of 0.97 (minimum 0.78).
* **Splits.** Leave one label out for the outer folds. Space groups with fewer than 200 entries are never held
  out and always train (MatFold `fraction_lower_limit`); there are 59 eligible groups under either label system.
  Leave one crystal system out over all 7 systems. The polymorph-exclusion variant is an extension of this study,
  not part of MatFold.
* **Check against MatFold.** `matfold6` runs MatFold 1.3.3 on every structure, keeps its JSON split definitions
  (recreatable with `MatFold.from_json`; the CSV tables are not stored, see `docs/DATA.md`) and stops unless its
  labels, compositions and every fold equal ours.

## Running

In Colab, `%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v61.py" <step>`; elsewhere,
`python run.py <command>` from this folder with `paths.drive_root` in `config/phase06.yaml` set. MatFold and
matminer are installed without dependencies (root `README.md`).
