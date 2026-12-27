# cpaudit_v4: few-shot recalibration on NOMAD 2018

This bundle produced `results/phase05_v1/`: recalibration of the fixed Regime B model with m labeled structures
of the unseen space group (paper Sections 2.6 and 3.7; Fig. 7; Fig. S5; Supplementary Table S7a-c). No model is
refitted except in the optional training arm.

## Steps

| Launcher step | `run.py` commands | What it does | Time (8 CPUs) |
|:--|:--|:--|:--|
| `setup` | `selftest`, `prereg` | self-tests; links the Regime B units (hashes recorded); decision-rule file | about 5 min |
| `phase5` | `phase5` | few-shot draws: 7 families x 2 targets x 4 schemes x the m grid x 500 draws | 3-6 min |
| `report5` | `report5` | summaries; decisions D5.0, H5, H5c, H5b; label budget m*; widths; sub-family table | 1-3 min |
| `figures` | `figures` | earlier paper figures (superseded; see `cpaudit_v102`) | 1-2 min |
| `train5` | `train5` | optional, exploratory: labels added to training instead of calibration (LightGBM refits, resumable) | 1-3 h |

Inputs (read only): `results/phase01_v1/`, `phase02_v1/`, `phase04_v1/`, and the SOAP features for `train5`.
Outputs: `phase05_v1/phase0/`, `draws/`, `train/`, `report/`.

## Design

* **Families.** The six held-out space groups and P6₃/mmc again with models refitted without Fd-3m. Model: the
  fixed Regime B predictor (mean of the five space-group-fold models). Residual: DFT value minus prediction.
* **Intervals.** Split conformal on |residual|, and the offset-corrected interval, the full conformal interval for
  y = μ̂(x) + b + ε. For this model the full conformal set equals jackknife+ with a leave-one-out offset (proof in
  `cpaudit/fewshot.py`, checked in the self-test), so it keeps the finite-sample guarantee.
* **Sampling schemes.** Random structures (with the exact finite-population reference law), whole composition
  groups ("clustered"), one structure per composition group, and the Fd-3m cell-setting transfer; a permutation
  null for the group schemes. Grid: m = 9, 10, 20, 30, 50 and 100 for random and clustered labels; 9, 10, 20, 30
  and 40 for one label per composition. 500 label sets per cell.
* **Decision rules.** In `phase0/PREREGISTRATION_phase5.md`: D5.0 (code check), H5 (spread of coverage for one
  label per composition against the permutation null; paper H8), H5c (harm from clustered labels; paper H9), H5b
  (offset correction narrows the interval where the Regime B error was mostly an offset; paper H10); see
  Supplementary Table S14c. The rule file also states an expected label budget, which is not a rule
  (Supplementary Material, deviation 9).

Supplementary Table S7d (random structures at m = 50 and 100) was computed later from these draws by
`cpaudit_v10` (`sitables10`).

## Running

In Colab, `%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v4.py" <step>`; elsewhere,
`python run.py <command>` from this folder with `paths.drive_root` in `config/phase05.yaml` set.
