# cpaudit_v3: failure detection on NOMAD 2018

This bundle produced `results/phase04_v1/`: scores that might flag the structures an interval misses when their
space group is unseen (paper Section 3.6; Fig. 6a-c; Figs. S3, S4; Supplementary Table S6). No model is refitted.

## Steps

| Launcher step | `run.py` commands | What it does | Time (8 CPUs) |
|:--|:--|:--|:--|
| `setup` | `selftest`, `prereg` | self-tests; links the 22 Regime B units (hashes recorded); decision-rule file | 3-5 min |
| `phase4` | `phase4` | scores for every held-out structure in the 6 leave-one-out and 5 leave-two-out configurations | 20-40 min |
| `report4` | `report4` | AUROC and average precision with cluster-bootstrap intervals, abstention curves, space-group level, flags, decisions, figure | 5-10 min |
| `figures` | `figures` | first set of paper figures (superseded; see `cpaudit_v102`) | 1-2 min |

Inputs (read only): `soap_features_corrected_v2.npz`, `results/phase01_v1/`, `results/phase02_v1/`. Outputs:
`phase04_v1/phase0/`, `scores/`, `report/`; `figures` wrote `paper_figures_v1/`, which is not part of this
repository. Scores are saved per configuration, so an interrupted step resumes when it is run again.

## Design

* **Outcome.** The structure is missed by the space-group-fold CV+ interval at α = 0.10 of its held-out space
  group. Secondary outcome: |error| above the in-distribution 90th percentile.
* **Scores.** CV+ width; kNN distance (standardized SOAP, PCA-50, k = 25); kernel-density dissimilarity (Schultz
  et al., npj Comput. Mater. 2025: Epanechnikov kernel, nearest-neighbor bandwidth, all standardized features);
  SD of the space-group-fold models; SD of a random-fold subsample ensemble (called "random-fold SD" in the paper);
  domain-classifier probability.
* **Analyses.** Pooled and within-space-group AUROC with a cluster bootstrap over composition groups; selective
  prediction (Geifman and El-Yaniv 2017); space-group-level Spearman correlation with a permutation p-value
  (descriptive); a conformal p-value flag on the kNN distance (Bates et al., Ann. Stat. 2023) with an
  in-distribution false-flag check.
* **Decision rules.** In `phase04_v1/phase0/PREREGISTRATION_phase4.md`: H4 and the threshold G4 (paper H7,
  Supplementary Table S14c), and a supplement on the Regime B bias and one-sided misses. Outcomes in
  `report/PHASE4_SUMMARY.md`.

## Code version

The rule file records code hash `e411f88d5433`. The archived bundle is release 3.1.1, which replaced that build
after the run and changed only a figure axis label and the wording of a confidence interval in the figure code;
the earlier build was not kept. The configuration hash, recomputed from the archived bundle, equals the one in
the rule file (`docs/PROVENANCE.md`).

## Running

In Colab, `%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v3.py" <step>`; elsewhere,
`python run.py <command>` from this folder with `paths.drive_root` in `config/phase04.yaml` set.
