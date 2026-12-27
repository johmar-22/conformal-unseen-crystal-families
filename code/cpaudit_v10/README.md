# cpaudit_v10: figure label corrections and Supplementary Tables S4f, S7d, S11e

This bundle produced `results/si_tables_v10/` (Supplementary Tables S4f, S7d and S11e) and a corrected set of
figures (`paper_figures_v6/`, superseded by `cpaudit_v101` and `cpaudit_v102`). No model is fitted and no
configuration value changed: `config/phase06.yaml` is byte-identical to that of `cpaudit_v9`.
Earlier steps of `cpaudit_v9` are included unchanged.

## Steps

| Launcher step | `run.py` commands | What it does | Output |
|:--|:--|:--|:--|
| `figures10` | `figures10 [--only ...]` | draws Figures 1-8 and S1-S7 with the `cpaudit_v9` code and data, then corrects labels before saving | `paper_figures_v6/` (`--only`: `paper_figures_v6_drafts/<UTC time>_<names>/`) |
| `sitables10` | `sitables10` | Supplementary Tables S4f, S7d, S11e and `CHECKS_v10.md` | `si_tables_v10/` |

Each output folder is refused if it exists and is not empty.

## figures10

The labels changed after drawing are listed in `FIGURES10_MANIFEST.json` (58 in all) together with the SHA-256 of
every input and the overlap check:

* "lattice" becomes "space group"; the six NOMAD families are space groups 12, 33, 167, 194, 206 and 227;
* "LOSO" and the rule-file names of hypotheses are removed;
* "Subsample-ensemble SD" becomes "Random-fold SD";
* Fig. 4e names the logistic classifier; Fig. 1c states that 10 or 20 families suffice only for a cross-fitted
  interval; Fig. 6f states that it uses the first repeat.

The run stops if a figure still contains "lattice", "LOSO", a rule-file hypothesis name or "Subsample-ensemble".

## sitables10

* **S4f.** NOMAD interval score of the held-out space group at α = 0.10, for every Regime B design.
* **S7d.** NOMAD few-shot recalibration with random structures (m = 20, 50 and 100) and clustered labels (m = 50
  and 100), split interval, 500 draws per cell.
* **S11e.** JARVIS-DFT interval score, first repeat: median over the held-out groups and the score in each group
  covered below 0.80.
* **CHECKS_v10.md** lists each number added to the text in the revision, with the file it comes from.

Every table is computed from files in `results/`; `SITABLES10_MANIFEST.json` lists them with their SHA-256.

## Running

```python
from google.colab import drive; drive.mount("/content/drive")
%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v10.py" figures10
%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v10.py" sitables10
```

Elsewhere, `python run.py sitables10` from this folder with `paths.drive_root` in `config/phase06.yaml` set.
