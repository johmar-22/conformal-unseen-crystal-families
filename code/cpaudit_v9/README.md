# cpaudit_v9: drawing code of the paper figures

This bundle contains the drawing code of Figures 1-8 and S1-S7. Its renders (`paper_figures_v5/`) were superseded:
`cpaudit_v10` corrected labels after drawing, `cpaudit_v101` added a label-placement check, and `cpaudit_v102`
fixed spelling, a dataset name and the shading of unbounded cells. All reuse this drawing code and the same data,
so for the figures of the paper see `cpaudit_v102` and `results/paper_figures_v8/`. Earlier steps of `cpaudit_v81`
are included unchanged.

## Steps

| Launcher step | `run.py` commands | What it does |
|:--|:--|:--|
| `figures9` | `figures9` | all 15 figures into `paper_figures_v5/`; refused if that folder exists and is not empty |
| `figures9 --only fig1 ...` | `figures9 --only ...` | chosen figures into a new time-stamped folder under `paper_figures_v5_drafts/` |

Nothing is fitted or recomputed: every number comes from a result file, and every file read is listed with its
SHA-256 in `FIGURES9_MANIFEST.json` (the run stops if a file outside `drive_root` was read). Every figure passes an
automatic check (`figcheck.py`) for overlapping text, labels on data and text cut by the figure edge before it is
saved.

## Figures

File names follow the drawing code; the paper numbers figures in order of citation (`docs/FIGURES.md`).

| File | Paper | Content | Drawn from |
|:--|:--|:--|:--|
| `fig1_study_design` | Fig. 1 | split designs, family sizes, families against the size threshold, workflow (every count read from a result file) | phase01, phase02 reports; phase06 audit, data, features; phase07 units; phase08 report |
| `fig2_regimeA_in_distribution` | Fig. 2 | Regime A on NOMAD (a-d) and one-per-composition Mondrian calibration (e-g) | phase01 report, phase02 post1 |
| `fig3_regimeB_unseen_lattice` | Fig. 3 | Regime B on NOMAD: coverage of the held-out space group by method | phase02 report |
| `fig4_mechanism` | Fig. 4 | mechanism (a-d) and no covariate overlap for weighted conformal prediction (e, f) | phase02 loso, overlap |
| `fig7_jarvis_unseen_groups` | Fig. 5 | JARVIS-DFT unseen space groups (a-d) and group-level guarantees (e, f) | phase07 unitsB, unitsH3; phase08 |
| `fig5_failure_detection` | Fig. 6 | failure detection, NOMAD (a-c) and JARVIS-DFT (d-f), never pooled | phase04 report; phase08 report, posthoc |
| `fig6_fewshot_nomad` | Fig. 7 | NOMAD few-shot recalibration (a-f) and the dispersion test (g, h) | phase05 report, posthoc |
| `fig8_jarvis_fewshot` | Fig. 8 | JARVIS-DFT few-shot recalibration of the three worst groups per target | phase08 fewshot, posthoc |
| `figS1` ... `figS7` | Figs. S1-S7 | calibration tail; formation transfer; detection AUROC matrix; space-group-level detection; sub-family transfer and training arm; JARVIS-DFT few-shot per group; hierarchical jackknife+ against CV+ | as above |

Composite figures reuse the drawing code of single figures: each part is drawn into a matplotlib sub-figure, its
panel letters (also those inside legends, such as "(a, b)") are re-assigned, and the whole page is checked once.

## Running

In Colab, `%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v9.py" figures9`; elsewhere,
`python run.py figures9` from this folder with `paths.drive_root` in `config/phase06.yaml` set.
