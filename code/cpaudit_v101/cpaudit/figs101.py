"""cpaudit v10.1: the v10 paper figures with one more check and fix: no point label may cross its axes edge.

Why: in v9 and v10, the label of Fm-3m in Fig. 6f (file fig5_failure_detection) crossed the y-axis line.
The point labels are placed by figs8._place_labels on the layout at that moment, at an offset in points from
their data point. Later layout steps (the outside legend, the corrected label texts of v10) can narrow an
axes, which moves a data point near the axes edge while its label keeps the same offset. The overlap check
(figcheck) compares texts and markers with each other, not with the axes lines, so it did not see this.

What v10.1 does, after the v10 label corrections and a settled draw, for every annotation placed at an offset
in points (the point labels with leader lines; nothing else uses that form):
* if a label's text box reaches beyond its axes box (2 px margin), all point labels of that panel are placed
  again by the same algorithm (figs8._place_labels: away from markers, reference lines, other labels and
  leader lines, and inside the axes), now on the final layout and with the crossing labels placed first, so
  that they get the first free spot; data points do not move;
* then it checks again, and the run stops if any label still crosses an axes edge.
Every re-placed label is logged per figure in FIGURES101_MANIFEST.json (old and new offset in points). Data, plotted
values and all other text are those of v10 (figs10.py, unchanged).
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from matplotlib.text import Annotation

from . import figs9 as F9
from . import figs10 as F10
from . import figs8 as F8
from . import pubstyle as PS

PAD_PX = 2.0


def _settle(fig, n=6):
    prev = None
    for _ in range(n):
        fig.draw_without_rendering()
        now = tuple(tuple(round(v, 6) for v in a.get_position().bounds) for a in fig.axes)
        if now == prev:
            return
        prev = now


def _point_labels(fig):
    for ax in fig.axes:
        for t in ax.texts:
            if isinstance(t, Annotation) and t.anncoords == "offset points" and t.get_visible() and t.get_text():
                yield ax, t


def _overshoot(ax, t, r):
    bb = t.get_window_extent(r)
    ab = ax.get_window_extent(r)
    dx = max(0.0, ab.x0 + PAD_PX - bb.x0) - max(0.0, bb.x1 - (ab.x1 - PAD_PX))
    dy = max(0.0, ab.y0 + PAD_PX - bb.y0) - max(0.0, bb.y1 - (ab.y1 - PAD_PX))
    return dx, dy


_JOBS: list = []                     # (fig, ax, args, kwargs) of every figs8._place_labels call
_ORIG_PLACE = F8._place_labels


def _recording_place_labels(fig, ax, *args, **kw):
    _JOBS.append((fig, ax, args, kw))
    return _ORIG_PLACE(fig, ax, *args, **kw)


def keep_labels_inside(fig):
    """If a point label crosses its axes edge on the final layout, place all labels of that panel again with
    the same algorithm (figs8._place_labels), now on the settled layout. Returns the list of re-placed labels."""
    r = fig.canvas.get_renderer()          # the figure was just drawn by figs10.leftovers
    redo = {id(ax) for ax, t in _point_labels(fig) if any(abs(v) > 0.5 for v in _overshoot(ax, t, r))}
    moves = []
    if not redo:                            # nothing to do: no extra draw, the figure stays exactly as in v10
        return moves
    _settle(fig)
    r = fig.canvas.get_renderer()
    for jf, ax, args, kw in list(_JOBS):
        if jf is not fig and getattr(jf, "figure", None) is not fig:
            continue
        if id(ax) not in redo:
            continue
        items = list(args[3])
        names = {t for _, _, t in items}
        bad = {t.get_text() for a_, t in _point_labels(fig) if a_ is ax and any(abs(v) > 0.5 for v in _overshoot(ax, t, r))}
        items = [it for it in items if it[2] in bad] + [it for it in items if it[2] not in bad]   # crossing labels first
        args = args[:3] + (items,) + args[4:]
        old = {t.get_text(): tuple(t.xyann) for t in list(ax.texts)
               if isinstance(t, Annotation) and t.anncoords == "offset points" and t.get_text() in names}
        for t in list(ax.texts):
            if isinstance(t, Annotation) and t.anncoords == "offset points" and t.get_text() in names:
                t.remove()
        _ORIG_PLACE(fig, ax, *args, **kw)
        new = {t.get_text(): tuple(t.xyann) for t in ax.texts
               if isinstance(t, Annotation) and t.anncoords == "offset points" and t.get_text() in names}
        for k_ in dict.fromkeys(t for _, _, t in items):     # placement order, so the report is the same every run
            if old.get(k_) != new.get(k_):
                moves.append(dict(label=k_, panel=ax.get_title(), offset_pt_before=old.get(k_),
                                  offset_pt_after=new.get(k_)))
    fig.draw_without_rendering()
    r = fig.canvas.get_renderer()
    left = [t.get_text() for ax, t in _point_labels(fig) if any(abs(v) > 0.5 for v in _overshoot(ax, t, r))]
    if left:
        raise F9._Skip(f"point labels still cross their axes edge: {left[:4]}")
    return moves


MOVES: dict[str, list] = {}


def _finalize101(orig):
    def finalize(fig, out_base, *a, **k):
        name = Path(out_base).name
        ch = F10.relabel(fig, name)
        left = F10.leftovers(fig)
        if left:
            raise F9._Skip(f"{name}: labels still to correct: {left[:4]}")
        MOVES[name] = keep_labels_inside(fig)
        F9._check_inside(fig)
        F10.CHANGES[name] = [dict(kind=c[0], old=c[1], new=c[2]) for c in ch]
        return orig(fig, out_base, *a, **k)
    return finalize


def run_figures101(cfg, only=None) -> dict:
    """Full set -> paper_figures_v7/ (refused if it exists and is not empty); --only -> paper_figures_v7_drafts/."""
    MOCK = os.environ.get("CPAUDIT_MOCK7", "") == "1"
    D = F9._dirs_from_cfg(cfg)
    F = dict(cfg.get("figures101", {}))
    alpha = float(cfg["models7"]["alpha_primary"])
    full = os.path.join(D.root, "paper_figures_mock101" if MOCK else F.get("figures_dir", "paper_figures_v7"))
    if only:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        out = os.path.join(D.root, F.get("drafts_dir", "paper_figures_v7_drafts"), stamp + "_" + "-".join(only))
        if os.path.exists(out):
            raise SystemExit(f"[figures101] {out} exists; wait a second and run again.")
    else:
        out = full
        if os.path.isdir(out) and os.listdir(out):
            raise SystemExit(f"[figures101] {out} already exists and is not empty; nothing was overwritten. "
                             "Rename that folder first if the full set should be drawn again.")
    os.makedirs(out, exist_ok=True)
    print(f"[figures101] reading from {D.root}; writing to {out}", flush=True)
    orig = PS.finalize_figure
    PS.finalize_figure = _finalize101(orig)
    F8._place_labels = _recording_place_labels
    F10.CHANGES.clear()
    MOVES.clear()
    _JOBS.clear()
    try:
        man = F9.make_figures9(D, out, only, alpha)
    finally:
        PS.finalize_figure = orig
        F8._place_labels = _ORIG_PLACE
        _JOBS.clear()
    if man["inputs_outside_root"]:
        raise RuntimeError(f"figures read files outside the Drive folder: {man['inputs_outside_root'][:3]}")
    man["version"] = "figures101"
    man["label_changes"] = F10.CHANGES
    man["point_labels_moved_inside"] = MOVES
    name = "FIGURES101_MANIFEST.json" if not only and not man["skipped"] else "FIGURES101_PARTIAL.json"
    with open(os.path.join(out, name), "w") as fh:
        json.dump(man, fh, indent=2, default=str)
    n = sum(len(v) for v in F10.CHANGES.values())
    m = sum(len(v) for v in MOVES.values())
    print(f"[figures101] {len(man['figures'])} figures saved, {len(man['skipped'])} skipped, {n} labels corrected, "
          f"{m} point labels moved inside their axes -> {name}", flush=True)
    for fig_name, mv in MOVES.items():
        for x in mv:
            print(f"[figures101]   {fig_name}: '{x['label']}' placed again, offset {x['offset_pt_before']} -> "
                  f"{x['offset_pt_after']} pt", flush=True)
    return man
