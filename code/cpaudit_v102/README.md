# cpaudit_v102: the figures of the paper

This bundle produced `results/paper_figures_v8/`, the 15 figures of the paper (Figures 1-8 and S1-S7). It is
`cpaudit_v101` with one added step, `figures102`; every other step is unchanged, including `sitables10`. No model
is fitted and no configuration value changed (`config/phase06.yaml` is byte-identical to that of `cpaudit_v9`).

## Steps

| Launcher step | `run.py` commands | What it does | Output |
|:--|:--|:--|:--|
| `figures102` | `figures102` | the `figures101` set with the text and shading fixes below | `paper_figures_v8/` (refused if it exists and is not empty) |
| `figures102 --only fig3 ...` | `figures102 --only ...` | chosen figures only | `paper_figures_v8_drafts/<UTC time>_<names>/` |
| `figures101`, `figures10` | as in the earlier bundles | earlier figure sets | `paper_figures_v7/`, `paper_figures_v6/` |
| `sitables10` | `sitables10` | Supplementary Tables S4f, S7d, S11e | `si_tables_v10/` |
| `setup` | `selftest` | all self-tests | none |

## figures102

`figures102` (`cpaudit/figs102.py`) draws with the `cpaudit_v9` code and data, applies the label corrections of
`cpaudit_v10` and the label-placement check of `cpaudit_v101`, and changes three things before each figure is
saved:

* **American spelling** in every text, tick labels and legends included: "coloured" became "colored" (Figure 4e
  legend) and "Labelled" / "labelled" became "Labeled" / "labeled" (axis labels of Figures 7, 8, S5 and S6). The
  rule also covers colour, labelling, unlabelled, grey, centre, modelling and analyse, which no figure contains.
* **Dataset name**: "JARVIS" standing alone became "JARVIS-DFT". The only case is the title of Figure 6f (file
  `fig5_failure_detection`), now "JARVIS-DFT (post hoc)". "repeat 1" left the title because the longer title did
  not fit inside the figure; the caption states that panels d to f use the first repeat.
* **Figure 3** (file `fig3_regimeB_unseen_lattice`): the 12 cells of the group-level column (K = 5 calibration
  space groups) hold an unbounded interval. They had been colored by their coverage of 1.00, the darkest blue,
  which reads as the best result. They are now drawn like the cells without a value (light gray, white hatching,
  gray text). The cell text, "1.00 / width inf", and the layout are unchanged.

The run stops if a figure still contains a British form, "JARVIS" without "-DFT" or "crystal famil", or if the
number of recolored cells differs from the number of cells with an infinite median width.
`FIGURES102_MANIFEST.json` lists the SHA-256 of every input file (154), the overlap check, the label changes of
`cpaudit_v10`, the label moves of `cpaudit_v101`, the 18 text changes and the 12 recolored cells.

## Checks

* 15 figures, 0 overlap issues, nothing cut by the figure edge (matplotlib 3.10.9).
* Compared with `paper_figures_v7/`, 8 figures are pixel-identical (Figures 1, 2, 5, S1, S2, S3, S4, S7). The other 7
  differ only inside the changed text lines or, for Figure 3, inside the group-level column.
* Two runs through the launcher gave pixel-identical PNG files.
* The self-test `t_figures102` checks the spelling and name rules, the forbidden-text check and the recoloring of
  an unbounded cell; all 104 self-tests pass (MAPIE cross-check skipped when MAPIE is not installed).

## Running

```python
from google.colab import drive; drive.mount("/content/drive")
%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v102.py" figures102
```

From the repository, `python tools/render_figures.py --out <empty folder>` runs `figures102` on `results/`. With
matplotlib 3.10 its PNG files are pixel-identical to `results/paper_figures_v8/`.
