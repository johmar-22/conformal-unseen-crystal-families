# Figures

The figures of the paper are `results/paper_figures_v8/`, drawn by `code/cpaudit_v102` (step `figures102`) from
the files in `results/`. Its input list, with the SHA-256 of every file read, is
`results/paper_figures_v8/FIGURES102_MANIFEST.json`. `figures/` holds the same files under the paper's numbers.

| Paper | `figures/` | `results/paper_figures_v8/` (name used by the drawing code) |
|:--|:--|:--|
| Figure 1 | `Figure_1.(pdf, png, svg)` | `fig1_study_design` |
| Figure 2 | `Figure_2.(pdf, png, svg)` | `fig2_regimeA_in_distribution` |
| Figure 3 | `Figure_3.(pdf, png, svg)` | `fig3_regimeB_unseen_lattice` |
| Figure 4 | `Figure_4.(pdf, png, svg)` | `fig4_mechanism` |
| Figure 5 | `Figure_5.(pdf, png, svg)` | `fig7_jarvis_unseen_groups` |
| Figure 6 | `Figure_6.(pdf, png, svg)` | `fig5_failure_detection` |
| Figure 7 | `Figure_7.(pdf, png, svg)` | `fig6_fewshot_nomad` |
| Figure 8 | `Figure_8.(pdf, png, svg)` | `fig8_jarvis_fewshot` |
| Figure S1 | `Figure_S1.(pdf, png, svg)` | `figS1_calibration_tail` |
| Figure S2 | `Figure_S2.(pdf, png, svg)` | `figS2_transfer_formation` |
| Figure S3 | `Figure_S3.(pdf, png, svg)` | `figS3_detection_auroc_matrix` |
| Figure S4 | `Figure_S4.(pdf, png, svg)` | `figS4_lattice_level_detection` |
| Figure S5 | `Figure_S5.(pdf, png, svg)` | `figS5_subfamily_and_training` |
| Figure S6 | `Figure_S6.(pdf, png, svg)` | `figS6_jarvis_fewshot_per_group` |
| Figure S7 | `Figure_S7.(pdf, png, svg)` | `figS7_hjplus_vs_cvplus` |

The drawing code numbers figures by the order in which they were designed; the paper numbers them in order of
citation. The code names `fig3_regimeB_unseen_lattice` and `figS4_lattice_level_detection` keep the word "lattice"
of the code; the figures themselves say "space group".

## How the figures were made

1. `cpaudit_v9` (`figures9`) holds the drawing code.
2. `cpaudit_v10` (`figures10`) draws with that code and data and corrects 58 labels after drawing ("lattice" to
   "space group" and others; listed in its README).
3. `cpaudit_v101` (`figures101`) adds a check that every point label lies inside its axes; it moved three labels in
   Figure 6f.
4. `cpaudit_v102` (`figures102`) writes every figure text in American spelling (Figures 4, 7, 8, S5, S6), names
   the dataset JARVIS-DFT in the title of Figure 6f, and draws the unbounded cells of Figure 3 (group-level
   column) like cells without a value. Figures 1, 2, 5, S1, S2, S3, S4 and S7 are pixel-identical to step 3.

`python tools/render_figures.py --out <empty folder>` repeats step 4 from `results/`. With matplotlib 3.10 the PNG
files are pixel-identical to `results/paper_figures_v8/`. Earlier renders by `cpaudit_v9` were stored in
`figures/` up to commit 401cc7d.
