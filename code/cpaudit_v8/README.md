# cpaudit_v8: JARVIS-DFT detection, few-shot recalibration and hierarchical jackknife+

This bundle produced `results/phase08_v1/`: failure detection, few-shot recalibration of the three worst groups
per target, the hierarchical jackknife+ and the per-group tables (paper Sections 3.4-3.7; Figs. 6d-f, 8, S6, S7;
Supplementary Tables S10, S12). It reads `results/phase07_v1/` and never modifies it. The earlier steps of
`cpaudit_v7` are included unchanged.

## Steps

Run in this order:

| Launcher step | `run.py` commands | What it does |
|:--|:--|:--|
| `setup8` | `setup8` | checks that the `cpaudit_v7` rule file, its rules and its inputs are unchanged and that all its units exist; then writes the addendum `PREREGISTRATION_phase6_v8.md` / `.json` with the operational details and the three worst-covered groups per target, before any result of this bundle |
| `scores8` | `scores8` | detection scores for every held-out structure (first repeat); kNN distance only for the second repeat and TBmBJ |
| `fewshot8` | `fewshot8` | few-shot recalibration of the three worst groups per target, with the NOMAD functions of `cpaudit_v4` |
| `hjplus8` | `hjplus8 [--target T ...]` | hierarchical jackknife+ |
| `report8` | `report8` | tables and decisions |
| `figures8` | `figures8` | earlier JARVIS-DFT figures (superseded; see `cpaudit_v102`) |

The earlier steps (`setup` ... `report7`) are as in `cpaudit_v7`. Outputs: `phase08_v1/` (`phase0/`, `scores/`,
`fewshot/`, `hjplus/`, `report/`); `figures8` wrote `paper_figures_v3/`, which is not part of this repository.

## Design

* **Scores.** kNN distance to training (as on NOMAD), kernel-density dissimilarity (Schultz et al. 2025), SD of
  the inner models, domain classifier, conformal kNN flag.
* **Few-shot.** H5-J of the `cpaudit_v7` rule file (paper H8), on the three worst groups per target, m = 10, 20
  and 30.
* **Hierarchical jackknife+.** Lee, Barber and Willett (arXiv:2306.06342 v4, App. C.2.2, eq. 20; Theorem 5:
  coverage at least 1 - 2α). In each outer fold of the first repeat, one model is fitted per training space group
  with that group left out, with one seed and a fixed row order for all models (a symmetric algorithm). Checked
  against eq. 20, written out literally, inside every unit. No decision rule was fixed for it; it is reported
  against its bound.
* **Report.** Per-group table (coverage, width, MAE, interval score, distance); shares below 0.90 and 0.80;
  Spearman correlation with a bootstrap over groups; group-level coverage at the nominal level; HJ+ against CV+
  and group-weighted CV+; H4-J and G4-J (paper H7); H5-J; the calibration-tail and ablation analysis (descriptive);
  the oxide subset; the comparison with NOMAD side by side, never pooled.
* **Checks.** Self-tests (`t_phase8`), a full run on the real features with synthetic targets, independent
  recomputation of every reported quantity from the saved files, and tests of the guards.

## Running

In Colab, `%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v8.py" <step>`; elsewhere,
`python run.py <command>` from this folder with `paths.drive_root` in `config/phase06.yaml` set. The hierarchical
jackknife+ for the formation energy took about 4-5 h on 8 CPUs.
