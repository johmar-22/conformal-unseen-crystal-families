# cpaudit_v5: post hoc NOMAD tables and the JARVIS-DFT data audit

This bundle produced `results/phase05_v1/posthoc/` (post hoc, not covered by a decision rule; Supplementary
Table S8) and `results/phase06_v1/audit/` (the JARVIS-DFT counts per space group and the scope decision;
Supplementary Tables S9a, b). No model is fitted.

## Steps

| Launcher step | `run.py` commands | What it does | Time |
|:--|:--|:--|:--|
| `setup` | `selftest` | self-tests (conformal, few-shot, post hoc, audit rules, figure overlap check) | 3-5 min |
| `posthoc5` | `posthoc5` | no-model interval from the same labels; residual intraclass correlation | about 1 min |
| `audit6` | `audit6` | JARVIS-DFT counts per space group and the scope decision | 2-4 min |
| `figures` | `figures` | earlier paper figures with an overlap check (superseded; see `cpaudit_v102`) | about 2 min |
| `all` | `posthoc5`, `audit6`, `figures` | | |

Outputs: `phase05_v1/posthoc/`, `phase06_v1/inputs/` (the JARVIS-DFT release zips, not redistributed; see
`docs/DATA.md`), `phase06_v1/audit/`. `figures` wrote `paper_figures_v2/`, which is not part of this repository.

## posthoc5

* The few-shot label sets (one structure per composition) are re-created with the seeds stored in
  `phase05_v1/phase0/PREREGISTRATION_phase5.json`. Every re-created draw is compared with the saved draw (model
  widths and coverages must be identical) before anything is written.
* No-model interval: full conformal for y = b + ε on the same labels, that is the offset-corrected interval
  without a model.
* ICC(1) of the residuals by composition group (ANOVA estimator for unequal group sizes) and its Spearman
  correlation with the clustered dispersion ratio. The 14 family-target pairs are not independent, so the
  correlation is descriptive.

## audit6

* Release: `jdft_3d-9-24-2025.json` (the file jarvis-tools 2026.6.12 loads as `dft_3d`; 93,902 entries), and the
  2022 release (75,993 entries) for comparison. The zips' SHA-256 values are recorded.
* Counts only; no target value is summarized. Duplicates by (reduced formula, space group) keep the entry with
  the lowest formation energy per atom (ties: lowest total energy per atom, then the JARVIS id).
* Oxides: primary rule, the most probable charge-balanced oxidation states give a negative state to O only
  (pymatgen); sensitivity, an element rule. Scope rule, fixed in `config/phase06.yaml` before this run: oxides are
  the primary scope only if both rules give at least 20 space groups with at least 200 structures; otherwise all
  chemistries are primary and oxides secondary. The rule was written after borderline group counts had been seen
  (Supplementary Material). Result: all chemistries primary (59 space groups), oxides secondary.

## Running

In Colab, `%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v5.py" <step>`; elsewhere,
`python run.py <command>` from this folder with `paths.drive_root` in `config/phase06.yaml` set.
