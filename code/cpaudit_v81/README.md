# cpaudit_v81: post hoc JARVIS-DFT analyses

This bundle produced `results/phase08_v1/posthoc/` (the post hoc entries of Supplementary Tables S12 and S13,
such as S12d and S13b). The analyses were designed
after the `cpaudit_v8` results had been seen and are not covered by a decision rule. The bundle reads
`results/phase07_v1/` and `results/phase08_v1/` and writes only `phase08_v1/posthoc/`. A rerun recomputes every
table and stops if any would change.

## Steps

| Launcher step | `run.py` commands | What it does |
|:--|:--|:--|
| `posthoc8` | `posthoc8` | the four post hoc analyses below |
| `figures81` | `figures81` | earlier JARVIS-DFT figures (superseded; see `cpaudit_v102`) |

The steps of `cpaudit_v8` (`setup8` ... `report8`) stop with "code changed" under this bundle, so the results of
`cpaudit_v8` stay final. `figures81` wrote `paper_figures_v4/`, which is not part of this repository, and refuses
to draw into a folder that already holds a complete set.

## posthoc8

1. **Few-shot interval against a no-model interval.** The label sets of `fewshot8` are re-created with the stored
   seeds and checked draw by draw against the saved draws; on each, a no-model interval is built from the same
   labels (offset-corrected full conformal on y, as in `posthoc5`). Also the 5% and 95% points of coverage over
   draws.
2. **Inner-model SD at group level.** Spearman correlation with group coverage (group bootstrap, permutation p),
   with CV+ width and kNN distance for comparison; abstention inside the three worst groups.
3. **Oxides.** Oxides with an ABO₃ formula (composition rule only; the structure is not checked) against other
   oxides.
4. **Degenerate group-level intervals.** The point mass 1/(K + 1) against α for HJ+, group-weighted CV+ and HCP,
   and the rank used by single subsampling.

## Running

```python
from google.colab import drive; drive.mount("/content/drive", force_remount=True)
%run "/content/drive/MyDrive/NOMAD_Uncer_Quan/code_bundles/cpaudit_run_v81.py" posthoc8
```

Elsewhere, `python run.py posthoc8` from this folder with `paths.drive_root` in `config/phase06.yaml` set.
