# cpaudit_v101: label-placement check of the figures

This bundle produced `paper_figures_v7/`, the figures of the first manuscript version (Figures 1-8 and S1-S7).
They were superseded by `cpaudit_v102` (`results/paper_figures_v8/`), which adds spelling, naming and shading
fixes on top of this bundle. `paper_figures_v7/` is not stored in this repository; this bundle redraws it from
`results/`. It is `cpaudit_v10` with one added check; every other step is unchanged, including `sitables10`. No
model is fitted and no configuration value changed.

## Steps

| Launcher step | `run.py` commands | What it does | Output |
|:--|:--|:--|:--|
| `figures101` | `figures101` | the `figures10` set plus a label-placement check | `paper_figures_v7/` (refused if it exists and is not empty) |
| `figures101 --only fig5 ...` | `figures101 --only ...` | chosen figures only | `paper_figures_v7_drafts/<UTC time>_<names>/` |
| `sitables10` | `sitables10` | as in `cpaudit_v10` | `si_tables_v10/` |

## figures101

`figures101` draws with the `cpaudit_v9` code and data and applies the label corrections of `cpaudit_v10`. It then
checks, after the final layout, that every point label lies inside its axes. A label that crosses an axis line is
placed again, with the same placer (`figs8._place_labels`) on the final layout and crossing labels first, and the
overlap check is repeated; the run stops if a label still crosses. Only label positions can move: no data,
marker, axis or text changes.

In the run that produced `paper_figures_v7/`, three labels in panel f of `fig5_failure_detection` (paper Fig. 6f)
moved (Fm-3m, P4/nmm, P-6m2); the other 14 figures are pixel-identical to those of `cpaudit_v10`. Each move is
listed in `FIGURES101_MANIFEST.json` (`point_labels_moved_inside`), with the SHA-256 of every input file.

## Running

```python
from google.colab import drive; drive.mount("/content/drive")
%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v101.py" figures101
```
