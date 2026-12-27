# cpaudit_v7: JARVIS-DFT models and conformal intervals

This bundle produced `results/phase07_v1/`: the JARVIS-DFT models, the interval methods in Regimes A and B, and
the group-level design (paper Sections 3.4-3.5; Fig. 5; Supplementary Tables S10, S11). It also contains the data,
feature and split steps of `cpaudit_v61` unchanged.

## Steps

| Launcher step | `run.py` commands | What it does |
|:--|:--|:--|
| `setup` | `selftest` | self-tests |
| `setup7` | `setup7` | design, input content hashes, timing, decision-rule file (before any fit) |
| `tune7` | `tune7 [--target T ...]` | cross-half nested tuning; resumable per trial |
| `fit7` | `fit7 [--target T ...] [--block B ...]` | all model units; resumable per unit |
| `report7` | `report7` | tables and the decisions of the rule file |
| `freeze6` ... `report6` | as in `cpaudit_v61` | data, features and splits (not rerun in the study) |

Targets: `formation`, `bandgap`, `tbmbj`. Blocks: `primary`, `regimeA`, `randinner`, `polyex`, `h3`, `rep2`,
`locso` (TBmBJ: `primary` only). `tune7` and `fit7` stop if the decision-rule file is missing or if the
configuration, the code or an input changed (content hashes, independent of the zlib build); `--allow-deviation`
lets a change through and logs it. Outputs: `phase07_v1/` (`phase0/`, `design/`, `tune/`, `unitsA/`, `unitsB/`,
`unitsH3/`, `report/`).

## Design

* **Targets.** Formation energy per atom (81,884 structures, 59 eligible groups); OptB88vdW band gap of
  non-metals (gap > 0; 22,475 structures, 31 groups); TBmBJ band gap of non-metals (7,829 structures, 10 groups;
  descriptive only).
* **Regime B.** MatFold's nested design with K = 10 outer folds: the eligible groups form two halves, each split
  into 5 outer folds; inside each outer training set, 5 inner folds by space group; groups below the size
  threshold always train and never calibrate. Methods: CV+; group-weighted CV+ (the weighting of Lee, Barber and
  Willett placed inside CV+, an extension of this study without a coverage proof); normalized CV+ (kNN scale);
  CQR-CV+ (α = 0.10); the Gaussian interval built from the SD of the inner models (MatFold's uncertainty score; not
  conformal). Contrasts: random inner folds (`randinner`), polymorph exclusion (`polyex`), a second fold
  assignment (`rep2`), leave one crystal system out (`locso`).
* **Regime A.** 10 splits grouped by reduced formula and stratified by space group: CV+ with random folds, split,
  Mondrian per space group, normalized split, CQR.
* **Group-level design (`h3`).** Two training pools, one per half of the eligible groups (with the small groups),
  each fitted with five seeds; for each fit, the groups of the other half are assigned to calibration and test at
  random 200 times. Methods: HCP (Lee et al., eq. 6) and single subsampling (Dunn, Wasserman and Ramdas 2023).
* **Tuning.** Cross-half nested: run `h0` excludes the groups of half 0 and serves the folds of half 0, `h1`
  likewise; Regime A is tuned on the proper-training set of its first split. Optuna TPE, 15 trials, early
  stopping, at most 2,000 boosting rounds.
* **Exact CV+.** `cvfast.py` finds the interval ends by bisection with exact term counts. It equals the
  brute-force definition bit for bit in the self-tests and is spot-checked inside every unit.
* **Decision rules.** In `phase07_v1/phase0/PREREGISTRATION_phase6.md`, written by `setup7` before any fit:
  H1-J (paper H1 and H2), G5 (H3), G3-J (H4), H3-J (H6), H4-J with G4-J (H7) and H5-J (H8); the last two are
  evaluated by `cpaudit_v8` (Supplementary Table S14c).

## Running

In Colab, `%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v7.py" <step>`; elsewhere,
`python run.py <command>` from this folder with `paths.drive_root` in `config/phase06.yaml` set. The model steps
need `features_v1.npz` (release asset) at `phase06_v1/features/`.
