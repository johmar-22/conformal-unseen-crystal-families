"""cpaudit v10: the paper figures (Fig. 1-8, S1-S7) with the label corrections of the 2026-12 review.

The drawing code, the data read and every plotted value are those of v9 (figs9.py, paperfigs.py, figs8.py,
figs81.py). v10 changes words only, after each figure is drawn and before it is saved:

* 'lattice' -> 'space group'. The six NOMAD families are the space groups C2/m (#12), Pna2_1 (#33),
  R-3c (#167), P6_3/mmc (#194), Ia-3 (#206) and Fd-3m (#227); 'lattice' was a misnomer.
* 'LOSO' (never defined in the paper) is removed: Fig. 4c, 4d and Fig. 7a, 7b.
* 'H5 support' / 'H5 reject' (hypothesis numbers the paper does not use) -> the rule thresholds (Fig. 7g, h).
* Fig. 6: 'Subsample-ensemble SD' -> 'Random-fold SD', marked (NOMAD) in the legend; the title of panel f
  says it uses repeat 1; the 0.70 line is named as a detection threshold (the caption states that the markers
  of panel f follow panels a and d).
* Fig. 4e names the classifier that is plotted (logistic regression, as in the code: p_logistic_<sg>).
* Fig. 1c: the 10 and 20 family lines hold for a cross-fitted interval (HJ+); split designs need training
  families as well.
* Fig. 5: the legend says that the fill color of panels a, b repeats the coverage, and that the hierarchical
  jackknife+ value is pooled over the 10 outer folds (each fold: one model per training group left out).

The run fails if a figure still contains 'lattice', 'LOSO', 'H<digit>'/'G<digit>' rule labels or
'Subsample-ensemble'. Every change is logged per figure in FIGURES10_MANIFEST.json.
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from matplotlib.text import Text
import functools

from matplotlib.ticker import FixedFormatter, FuncFormatter

from . import figs9 as F9
from . import pubstyle as PS
from .pubstyle import LATTICE_TEX

FD = LATTICE_TEX["Fd-3m"]

# whole-string replacements (applied first, in every figure)
EXACT = {
    "Subsample-ensemble SD": "Random-fold SD",
    "1.25 (H5 support)": "1.25: limit for support",
    "1.5 (H5 reject)": "1.5: limit for rejection",
    "LOSO CV+ (no labels)": "CV+, no labels",
    "Width (squares: LOSO CV+)": "Width (squares: CV+, no labels)",
    "MAE relative to the LOSO ensemble": "MAE relative to the leave-one-out ensemble",
    "Domain classifier, SOAP PCA-50": "Logistic domain classifier, SOAP PCA-50",
    "decision threshold 0.70, fixed in advance (a, d)": "detection threshold 0.70, fixed in advance (a, d)",
    "Family (lattice or space group)": "Family (space group)",
    "marker area ~ group size (a, b)": "marker area ~ group size; fill color = coverage (a, b)",
    "hierarchical jackknife+, 10 outer folds (e, f)": "hierarchical jackknife+, pooled over 10 outer folds (e, f)",
}
# regular-expression replacements (applied second, in every figure)
REGEX = [
    (re.compile(r"leave one lattice\nout \("), "leave one space\ngroup out ("),     # Fig. 1d box: keep the line short
    (re.compile(r"^bounded group-level interval, "), "cross-fitted (HJ+) interval bounded, "),
    (re.compile(r"(\$\\geq\$ 20 families) \(c\)$"), r"\1; split designs need more (c)"),
    (re.compile(r"^JARVIS groups \(post hoc\)"), "JARVIS, repeat 1 (post hoc)"),
]
# per figure: tick labels and legend-only entries
PER_FIG = {
    "fig4_mechanism": {"ticks": {"LOSO": "with " + FD}},
    "fig6_fewshot_nomad": {"ticks": {"LOSO": "0"}},
    "fig5_failure_detection": {"legend": {"Random-fold SD": "Random-fold SD (NOMAD)"}},
}
FORBIDDEN = re.compile(r"[Ll]attice|LOSO|Subsample-ensemble|\b[HG]\d")

_WORD = re.compile(r"\b([Ll])attice(s?)\b(-|\s+SD\b|\s+folds?\b|\s+level\b)?")


def space_group(s: str) -> str:
    """'lattice' -> 'space group'; hyphenated where it modifies a noun ('space-group folds')."""
    def rep(m):
        cap, plural, nxt = m.group(1), m.group(2), m.group(3) or ""
        base = ("S" if cap == "L" else "s") + "pace group" + plural
        if not plural and nxt:
            base = base.replace(" ", "-")
        return base + nxt
    return _WORD.sub(rep, s)


def relabel_string(s: str, fig_name: str, where: str) -> str:
    if not s:
        return s
    o = s
    s = EXACT.get(s, s)
    for rx, new in REGEX:
        s = rx.sub(new, s)
    if where == "tick":
        s = PER_FIG.get(fig_name, {}).get("ticks", {}).get(s, s)
    if where == "legend":
        s = PER_FIG.get(fig_name, {}).get("legend", {}).get(s, s)
    s = space_group(s)
    return s if s != o else o


def _axes_of(fig):
    seen = set()
    for a in fig.findobj(lambda o: hasattr(o, "xaxis") and hasattr(o, "yaxis")):
        if id(a) not in seen:
            seen.add(id(a))
            yield a


def relabel(fig, fig_name: str) -> list[tuple[str, str, str]]:
    """Apply the corrections to every text of the figure (sub-figures, legends, tick formatters included).
    Returns the list of (kind, old, new)."""
    changes = []
    legend_texts = set()
    for leg in fig.findobj(lambda o: o.__class__.__name__ == "Legend"):
        for t in leg.get_texts():
            legend_texts.add(id(t))
    for ax in _axes_of(fig):
        for axis in (ax.xaxis, ax.yaxis):
            fmt = axis.get_major_formatter()
            if isinstance(fmt, FixedFormatter):          # set_ticklabels without a FixedLocator
                new = [relabel_string(str(s), fig_name, "tick") for s in fmt.seq]
                for o, n in zip(fmt.seq, new):
                    if o != n:
                        changes.append(("tick", str(o), n))
                fmt.seq = new
            elif (isinstance(fmt, FuncFormatter) and isinstance(fmt.func, functools.partial)
                  and fmt.func.args and isinstance(fmt.func.args[0], dict)):   # set_ticklabels with fixed ticks
                d = fmt.func.args[0]
                for k, o in list(d.items()):
                    n = relabel_string(str(o), fig_name, "tick")
                    if n != o:
                        changes.append(("tick", str(o), n))
                        d[k] = n
    for t in fig.findobj(Text):
        s = t.get_text()
        n = relabel_string(s, fig_name, "legend" if id(t) in legend_texts else "text")
        if n != s:
            t.set_text(n)
            changes.append(("legend" if id(t) in legend_texts else "text", s, n))
    return changes


def leftovers(fig) -> list[str]:
    fig.draw_without_rendering()
    out = []
    for t in fig.findobj(Text):
        s = t.get_text()
        if t.get_visible() and s and FORBIDDEN.search(re.sub(r"\$[^$]*\$", "", s)):
            out.append(s)
    return sorted(set(out))


CHANGES: dict[str, list] = {}


def _finalize10(orig):
    def finalize(fig, out_base, *a, **k):
        name = Path(out_base).name
        ch = relabel(fig, name)
        left = leftovers(fig)
        if left:
            raise F9._Skip(f"{name}: labels still to correct: {left[:4]}")
        F9._check_inside(fig)
        CHANGES[name] = [dict(kind=c[0], old=c[1], new=c[2]) for c in ch]
        return orig(fig, out_base, *a, **k)
    return finalize


def run_figures10(cfg, only=None) -> dict:
    """Full set -> <figures10.figures_dir>/ (refused if it exists and is not empty); --only -> drafts folder."""
    MOCK = os.environ.get("CPAUDIT_MOCK7", "") == "1"
    D = F9._dirs_from_cfg(cfg)
    F = dict(cfg.get("figures10", {}))
    alpha = float(cfg["models7"]["alpha_primary"])
    full = os.path.join(D.root, "paper_figures_mock10" if MOCK else F.get("figures_dir", "paper_figures_v6"))
    if only:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        out = os.path.join(D.root, F.get("drafts_dir", "paper_figures_v6_drafts"), stamp + "_" + "-".join(only))
        if os.path.exists(out):
            raise SystemExit(f"[figures10] {out} exists; wait a second and run again.")
    else:
        out = full
        if os.path.isdir(out) and os.listdir(out):
            raise SystemExit(f"[figures10] {out} already exists and is not empty; nothing was overwritten. "
                             "Rename that folder first if the full set should be drawn again.")
    os.makedirs(out, exist_ok=True)
    print(f"[figures10] reading from {D.root}; writing to {out}", flush=True)
    orig = PS.finalize_figure
    PS.finalize_figure = _finalize10(orig)
    CHANGES.clear()
    try:
        man = F9.make_figures9(D, out, only, alpha)
    finally:
        PS.finalize_figure = orig
    if man["inputs_outside_root"]:
        raise RuntimeError(f"figures read files outside the Drive folder: {man['inputs_outside_root'][:3]}")
    man["version"] = "figures10"
    man["label_changes"] = CHANGES
    name = "FIGURES10_MANIFEST.json" if not only and not man["skipped"] else "FIGURES10_PARTIAL.json"
    with open(os.path.join(out, name), "w") as fh:
        json.dump(man, fh, indent=2, default=str)
    n = sum(len(v) for v in CHANGES.values())
    print(f"[figures10] {len(man['figures'])} figures saved, {len(man['skipped'])} skipped, "
          f"{n} labels corrected -> {name}", flush=True)
    return man
