"""cpaudit v10.2: the paper figures of v10.1 with American spelling, one dataset name and the unbounded cells
of Fig. 3 drawn as "no finite interval".

The drawing code, the data read and every plotted value are those of v9/v10/v10.1 (figs9.py, paperfigs.py,
figs8.py, figs81.py, figs10.py, figs101.py). After each figure is drawn, the v10 label corrections and the
v10.1 point-label check run as before; v10.2 adds three things before saving:

* American spelling in every text of every figure (tick labels and legends included): 'coloured' -> 'colored'
  (Fig. 4e legend), 'Labelled' / 'labelled' -> 'Labeled' / 'labeled' (Fig. 7, Fig. 8, Fig. S5, Fig. S6 axis
  labels), and the same rule for colour, labelling, unlabelled, grey, centre, modelling, analyse.
* 'JARVIS' -> 'JARVIS-DFT' wherever the name stands alone (Fig. 6f title), as in the text of the paper.
* Fig. 3 (file fig3_regimeB_unseen_lattice): a cell whose interval is unbounded (median width infinite,
  text 'width inf') was coloured by its coverage of 1.00, the darkest blue, which reads as the best cell. It is
  now drawn like a cell without a value: light gray with white hatching and gray text; the text itself
  ('1.00 / width inf') is kept, and the layout does not move (the caption explains the hatching).

The run stops if a figure still contains a British form, 'JARVIS' without '-DFT', 'crystal famil', or if the
number of recolored Fig. 3 cells differs from the number of 'width inf' cells. Every change is logged per
figure in FIGURES102_MANIFEST.json ('label_changes_v102', 'unbounded_cells_v102'), next to the v10 label
changes and the v10.1 label moves.
"""
from __future__ import annotations

import functools
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from matplotlib.patches import Rectangle
from matplotlib.text import Text
from matplotlib.ticker import FixedFormatter, FuncFormatter

from . import figs8 as F8
from . import figs9 as F9
from . import figs10 as F10
from . import figs101 as F101
from . import pubstyle as PS

FIG3 = "fig3_regimeB_unseen_lattice"
NA_FACE = "#F2F2F2"                    # as the n/a cells of paperfigs._heatmap
NA_HATCH = "////"

# American spelling (word level; case kept)
US = [
    (re.compile(r"\b([Cc])olour(ed|ing|s)?\b"), lambda m: m.group(1) + "olor" + (m.group(2) or "")),
    (re.compile(r"\b([Uu])nlabelled\b"), lambda m: m.group(1) + "nlabeled"),
    (re.compile(r"\b([Ll])abelled\b"), lambda m: m.group(1) + "abeled"),
    (re.compile(r"\b([Ll])abelling\b"), lambda m: m.group(1) + "abeling"),
    (re.compile(r"\b([Gg])rey\b"), lambda m: m.group(1) + "ray"),
    (re.compile(r"\b([Cc])entre(s|d)?\b"), lambda m: m.group(1) + "enter" + (m.group(2) or "")),
    (re.compile(r"\b([Mm])odelling\b"), lambda m: m.group(1) + "odeling"),
    (re.compile(r"\b([Aa])nalys(e|ed|ing)\b"), lambda m: m.group(1) + "nalyz" + m.group(2)),
]
TITLE6F = "JARVIS-DFT (post hoc)"   # Fig. 6f title, first line (was "JARVIS, repeat 1 (post hoc)"; the caption says repeat 1)
NAMES = [(re.compile(r"^JARVIS, repeat 1 \(post hoc\)(?=\n)"), lambda m: TITLE6F),
         (re.compile(r"\bJARVIS\b(?!-DFT)"), lambda m: "JARVIS-DFT")]
FORBIDDEN = re.compile(r"(?i)colour|labell|\bgrey\b|centre|modelling|\banalys(e|ed|ing)\b|crystal famil"
                       r"|\bJARVIS\b(?!-DFT)")


def relabel_string(s: str) -> str:
    if not s:
        return s
    o = s
    for rx, f in US + NAMES:
        s = rx.sub(f, s)
    return s if s != o else o


def _relabel(fig) -> list[tuple[str, str, str]]:
    """Same traversal as figs10.relabel (texts, legends, tick formatters), with the v10.2 rules."""
    changes = []
    for ax in F10._axes_of(fig):
        for axis in (ax.xaxis, ax.yaxis):
            fmt = axis.get_major_formatter()
            if isinstance(fmt, FixedFormatter):
                new = [relabel_string(str(s)) for s in fmt.seq]
                changes += [("tick", str(o), n) for o, n in zip(fmt.seq, new) if o != n]
                fmt.seq = new
            elif (isinstance(fmt, FuncFormatter) and isinstance(fmt.func, functools.partial)
                  and fmt.func.args and isinstance(fmt.func.args[0], dict)):
                d = fmt.func.args[0]
                for k, o in list(d.items()):
                    n = relabel_string(str(o))
                    if n != o:
                        changes.append(("tick", str(o), n))
                        d[k] = n
    for t in fig.findobj(Text):
        s = t.get_text()
        n = relabel_string(s)
        if n != s:
            t.set_text(n)
            changes.append(("text", s, n))
    return changes


def gray_unbounded(fig) -> list[dict]:
    """Fig. 3: draw every cell whose text says 'width inf' like an n/a cell (light gray, white hatching, gray
    text). Returns one record per recolored cell; stops if a cell has no rectangle under its text."""
    done = []
    for t in fig.findobj(Text):
        s = t.get_text()
        if t.get_gid() != "cell" or "width \u221e" not in s:
            continue
        ax = t.axes
        x, y = t.get_position()
        j, i = int(round(x - 0.5)), int(round(y - 0.5))
        rects = [p for p in ax.patches if isinstance(p, Rectangle)
                 and abs(p.get_x() - j) < 1e-9 and abs(p.get_y() - i) < 1e-9]
        if len(rects) != 1:
            raise F9._Skip(f"{FIG3}: no unique cell under '{s!r}' at ({j}, {i})")
        r = rects[0]
        r.set_facecolor(NA_FACE)
        r.set_edgecolor("white")
        r.set_hatch(NA_HATCH)
        t.set_color(PS.PALETTE["grey_mid"])
        done.append(dict(row=i, column=j, text=s.replace("\n", " / ")))
    return done


def leftovers(fig) -> list[str]:
    """Texts that still break the v10.2 rules. No draw here: the figure was just drawn by figs10.leftovers
    (an extra draw could move a constrained layout and change figures that have no text change)."""
    return sorted({t.get_text() for t in fig.findobj(Text)
                   if t.get_visible() and t.get_text() and FORBIDDEN.search(re.sub(r"\$[^$]*\$", "", t.get_text()))})


CHANGES: dict[str, list] = {}
UNBOUNDED: dict[str, list] = {}


def _finalize102(orig):
    def finalize(fig, out_base, *a, **k):
        name = Path(out_base).name
        ch10 = F10.relabel(fig, name)                         # v10 corrections, as before
        ch = _relabel(fig)                                    # v10.2: spelling and dataset name (no draw)
        if name == FIG3:
            cells = gray_unbounded(fig)
            n_inf = sum(1 for t in fig.findobj(Text) if t.get_gid() == "cell" and "width \u221e" in t.get_text())
            if not cells or len(cells) != n_inf:
                raise F9._Skip(f"{FIG3}: {len(cells)} cells recolored, {n_inf} cells with an unbounded interval")
            UNBOUNDED[name] = cells
        left = F10.leftovers(fig)                             # the one draw of v10 / v10.1, then both checks
        if left:
            raise F9._Skip(f"{name}: labels still to correct: {left[:4]}")
        left = leftovers(fig)
        if left:
            raise F9._Skip(f"{name}: British spelling or dataset name left: {left[:4]}")
        F101.MOVES[name] = F101.keep_labels_inside(fig)       # v10.1 check, on the final texts
        F9._check_inside(fig)
        F10.CHANGES[name] = [dict(kind=c[0], old=c[1], new=c[2]) for c in ch10]
        CHANGES[name] = [dict(kind=c[0], old=c[1], new=c[2]) for c in ch]
        return orig(fig, out_base, *a, **k)
    return finalize


def run_figures102(cfg, only=None) -> dict:
    """Full set -> paper_figures_v8/ (refused if it exists and is not empty); --only -> paper_figures_v8_drafts/."""
    MOCK = os.environ.get("CPAUDIT_MOCK7", "") == "1"
    D = F9._dirs_from_cfg(cfg)
    F = dict(cfg.get("figures102", {}))
    alpha = float(cfg["models7"]["alpha_primary"])
    full = os.path.join(D.root, "paper_figures_mock102" if MOCK else F.get("figures_dir", "paper_figures_v8"))
    if only:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        out = os.path.join(D.root, F.get("drafts_dir", "paper_figures_v8_drafts"), stamp + "_" + "-".join(only))
        if os.path.exists(out):
            raise SystemExit(f"[figures102] {out} exists; wait a second and run again.")
    else:
        out = full
        if os.path.isdir(out) and os.listdir(out):
            raise SystemExit(f"[figures102] {out} already exists and is not empty; nothing was overwritten. "
                             "Rename that folder first if the full set should be drawn again.")
    os.makedirs(out, exist_ok=True)
    print(f"[figures102] reading from {D.root}; writing to {out}", flush=True)
    orig = PS.finalize_figure
    PS.finalize_figure = _finalize102(orig)
    F8._place_labels = F101._recording_place_labels
    F10.CHANGES.clear(); F101.MOVES.clear(); F101._JOBS.clear(); CHANGES.clear(); UNBOUNDED.clear()
    try:
        man = F9.make_figures9(D, out, only, alpha)
    finally:
        PS.finalize_figure = orig
        F8._place_labels = F101._ORIG_PLACE
        F101._JOBS.clear()
    if man["inputs_outside_root"]:
        raise RuntimeError(f"figures read files outside the Drive folder: {man['inputs_outside_root'][:3]}")
    man["version"] = "figures102"
    man["label_changes"] = F10.CHANGES
    man["point_labels_moved_inside"] = F101.MOVES
    man["label_changes_v102"] = CHANGES
    man["unbounded_cells_v102"] = UNBOUNDED
    name = "FIGURES102_MANIFEST.json" if not only and not man["skipped"] else "FIGURES102_PARTIAL.json"
    with open(os.path.join(out, name), "w") as fh:
        json.dump(man, fh, indent=2, default=str)
    n = sum(len(v) for v in CHANGES.values())
    u = sum(len(v) for v in UNBOUNDED.values())
    m = sum(len(v) for v in F101.MOVES.values())
    print(f"[figures102] {len(man['figures'])} figures saved, {len(man['skipped'])} skipped, {n} texts changed "
          f"(spelling, dataset name), {u} unbounded Fig. 3 cells drawn as no finite interval, "
          f"{m} point labels moved inside their axes -> {name}", flush=True)
    for fig_name, ch in CHANGES.items():
        for c in ch:
            print(f"[figures102]   {fig_name}: {c['old']!r} -> {c['new']!r}", flush=True)
    for fig_name, mv in F101.MOVES.items():
        for x in mv:
            print(f"[figures102]   {fig_name}: '{x['label']}' placed again, offset {x['offset_pt_before']} -> "
                  f"{x['offset_pt_after']} pt", flush=True)
    return man
