"""cpaudit v10: new Supplementary tables and the checks behind the revised text (2026-12 review).

Nothing is fitted or recomputed from features: every number is read from a result file of Phases 1-8 and,
where needed, combined by simple arithmetic shown in the code. Output: <drive_root>/si_tables_v10/ (refused if
it exists and is not empty), with SITABLES10_MANIFEST.json listing the SHA-256 of every file read.

Tables
  S4f  NOMAD, Regime B: interval score (Gneiting & Raftery 2007, alpha = 0.10) of the held-out space group,
       per method, as stored in phase2_loso_all.csv / phase2_l2o_all.csv (group == 'heldout').
  S7d  NOMAD few-shot: random-structure sampling (m = 20, 50, 100) and clustered labels at m = 50, 100, split
       interval: mean coverage of new structures or compositions and P(coverage < 0.80) over 500 draws, from
       phase5_summary.csv (scheme random / clustered, null == False).
  S11e JARVIS-DFT, Regime B: interval score per method (repeat 1, alpha = 0.10): median over groups and the
       value in each group with CV+ coverage < 0.80, from phase07 unitsB/<target>_{primary,randinner}_r1_o*.csv
       and phase08 hjplus/<target>_hj_o*.csv (group rows; the 'ALL' rows are excluded).

Checks (CHECKS_v10.md; each line gives the value and the file it comes from)
  per-method coverage of the band-gap groups below 0.80 (normalized CV+, CQR, group-weighted CV+); smallest
  few-shot budget m* per cell with the exact exchangeable P(coverage < 0.80) at m = 9, 10, 20; infinite
  one-per-composition intervals in Fig. 2e-g; composition groups left at m = 40; hierarchical jackknife+
  models per outer fold; Fd-3m band-gap MAE on all structures and on the unlabelled ones; detection rule
  details (H4 and H4-J); MAE of each held-out space group before and after refitting without Fd-3m.
"""
from __future__ import annotations

import glob
import json
import math
import os
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from scipy.stats import beta as Beta

from .config import sha256_file

ALPHA = 0.10
ORDER = ["C2/m", "Pna21", "R-3c", "P63/mmc", "Ia-3", "Fd-3m"]
TN = {"bandgap": "BG", "formation": "FE"}


class Reader:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        self.used: dict[str, str] = {}

    def p(self, *parts):
        return os.path.join(self.root, *parts)

    def csv(self, *parts, **kw):
        f = self.p(*parts)
        self.used[f] = sha256_file(f)
        return pd.read_csv(f, **kw)

    def json(self, *parts):
        f = self.p(*parts)
        self.used[f] = sha256_file(f)
        with open(f) as fh:
            return json.load(fh)

    def many(self, pattern):
        fs = sorted(glob.glob(self.p(pattern)))
        if not fs:
            raise FileNotFoundError(self.p(pattern))
        return pd.concat([self.csv(os.path.relpath(f, self.root)) for f in fs], ignore_index=True)


def f3(x):
    return "∞" if np.isinf(x) else ("n/a" if not np.isfinite(x) else f"{x:.3f}")


# ----------------------------------------------------------------------------------------------- S4f
def table_s4f(R: Reader) -> pd.DataFrame:
    A = R.csv("phase02_v1", "report", "phase2_loso_all.csv")
    B = R.csv("phase02_v1", "report", "phase2_l2o_all.csv")
    cols = [("loso", "cvplus_lattice", "CV+, space-group folds"), ("loso", "cvplus_random_in", "CV+, random inner folds"),
            ("loso", "ncvplus_knn", "Normalized CV+"), ("loso", "cqr_cvplus", "CQR"),
            ("loso", "cvplus_lattice_noFd3m_cal", "CV+ without Fd-3m (calibration)"),
            ("l2o", "cvplus_lattice", "CV+, refit without Fd-3m"), ("loso", "group_level", "Group-level (K = 5)")]
    rows = []
    for t in ("bandgap", "formation"):
        for h in ORDER:
            r = dict(target=TN[t], heldout=h)
            for src, m, lab in cols:
                D = A if src == "loso" else B
                d = D[(D.target == t) & (D.heldout == h) & (D.method == m) & (D.group == "heldout")
                      & np.isclose(D.alpha, ALPHA)]
                r[lab] = float(d.interval_score.iloc[0]) if len(d) == 1 else np.nan
            rows.append(r)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------- S7d
FAM = [("loso", h) for h in ORDER] + [("l2o", "P63/mmc")]


def table_s7d(R: Reader) -> pd.DataFrame:
    S = R.csv("phase05_v1", "report", "phase5_summary.csv")
    S = S[(S.null.astype(str) == "False") & (S.method == "split")]
    cells = [("random", 20), ("random", 50), ("random", 100), ("clustered", 50), ("clustered", 100)]
    rows = []
    for t in ("bandgap", "formation"):
        for d, h in FAM:
            r = dict(target=TN[t], family=h + (" (refit without Fd-3m)" if d == "l2o" else ""))
            for sch, m in cells:
                x = S[(S.target == t) & (S.design == d) & (S.heldout == h) & (S.scheme == sch) & (S.m == m)]
                if len(x) != 1:
                    raise ValueError(f"phase5_summary: {len(x)} rows for {t} {d} {h} {sch} m={m}")
                x = x.iloc[0]
                r[f"{sch} m={m}: mean coverage"] = float(x.mean_cov)
                r[f"{sch} m={m}: P(cov<0.80)"] = float(x.p_below)
                if int(x.n_draws) != 500:
                    raise ValueError(f"phase5_summary: {int(x.n_draws)} draws for {t} {d} {h} {sch} m={m}")
            rows.append(r)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------------------------- S11e
METH = [("primary", "cvplus", "CV+"), ("randinner", "cvplus", "CV+, random inner folds"),
        ("primary", "ncvplus", "Normalized CV+"), ("primary", "cqr_cvplus", "CQR"),
        ("primary", "cvplus_gw", "Group-weighted CV+"), ("hjplus", "hjplus", "HJ+"),
        ("primary", "enssd", "Inner-model SD (Gaussian)")]


def _jarvis_units(R: Reader, t: str) -> pd.DataFrame:
    U = []
    for blk in ("primary", "randinner"):
        d = R.many(os.path.join("phase07_v1", "unitsB", f"{t}_{blk}_r1_o*.csv"))
        d["block"] = blk
        U.append(d)
    h = R.many(os.path.join("phase08_v1", "hjplus", f"{t}_hj_o*.csv"))
    h["block"] = "hjplus"
    U.append(h)
    U = pd.concat(U, ignore_index=True)
    U = U[(U.group.astype(str) != "ALL") & np.isclose(U.alpha, ALPHA)].copy()
    U["group"] = U.group.astype(int)
    return U


def table_s11e(R: Reader) -> pd.DataFrame:
    """One row per method; for each target the median over groups and the groups with CV+ coverage < 0.80."""
    out = {lab: dict(method=lab) for _, _, lab in METH}
    for t in ("formation", "bandgap"):
        U = _jarvis_units(R, t)
        G = R.csv("phase08_v1", "report", f"{t}_groups.csv").set_index("group").symbol
        cv = U[(U.block == "primary") & (U.method == "cvplus")].set_index("group").coverage
        low = sorted(cv[cv < 0.80].index, key=lambda g: cv[g])
        for blk, m, lab in METH:
            d = U[(U.block == blk) & (U.method == m)].set_index("group")
            if d.index.duplicated().any():
                raise ValueError(f"{t} {blk} {m}: a group appears in more than one outer fold")
            if len(d) != len(cv):
                raise ValueError(f"{t} {blk} {m}: {len(d)} groups, expected {len(cv)}")
            out[lab][f"{TN[t]}: median over {len(d)} groups"] = float(d.interval_score.median())
            for g in low:
                out[lab][f"{TN[t]}: {G.get(g, g)}"] = float(d.interval_score[g])
    return pd.DataFrame(list(out.values()))


# ----------------------------------------------------------------------------------------------- checks
def checks(R: Reader) -> list[str]:
    L = []
    # 1. band-gap groups below 0.80 under CV+, coverage per method (repeat 1)
    for t in ("bandgap", "formation"):
        U = _jarvis_units(R, t)
        G = R.csv("phase08_v1", "report", f"{t}_groups.csv").set_index("group").symbol
        P = U[U.block == "primary"].pivot_table(index="group", columns="method", values="coverage")
        low = P[P.cvplus < 0.80].sort_values("cvplus")
        L.append(f"## {t}: groups with repeat-1 CV+ coverage < 0.80 (phase07 unitsB {t}_primary_r1_o*.csv)")
        for g, r in low.iterrows():
            L.append(f"* {G.get(g, g)}: CV+ {r.cvplus:.3f}; normalized CV+ {r.ncvplus:.3f}; CQR {r.cqr_cvplus:.3f}; "
                     f"group-weighted CV+ {r.cvplus_gw:.3f}; lifted to >= 0.85 by normalized "
                     f"{r.ncvplus >= 0.85}, CQR {r.cqr_cvplus >= 0.85}, group-weighted {r.cvplus_gw >= 0.85}")
        n85 = {m: int((P[m] < 0.85).sum()) for m in ("cvplus", "ncvplus", "cqr_cvplus", "cvplus_gw")}
        L.append(f"* groups below 0.85 ({len(P)} groups, repeat 1): {n85}")
        two = R.many(os.path.join("phase07_v1", "unitsB", f"{t}_rep2_r2_o*.csv"))
        two = two[(two.group.astype(str) != "ALL") & np.isclose(two.alpha, ALPHA)].copy()
        two["group"] = two.group.astype(int)
        one = U[U.block == "primary"][["group", "method", "coverage"]]
        P2 = (pd.concat([one, two[["group", "method", "coverage"]]]).groupby(["group", "method"]).coverage.mean()
              .unstack())          # mean over the repeats that ran the method (CQR: repeat 1 only), as Fig. 5c, d
        for g in low.index:
            r = P2.loc[g]
            L.append(f"* {G.get(g, g)}, mean over repeats (as in Fig. 5c, d): CV+ {r.cvplus:.3f}; normalized CV+ "
                     f"{r.ncvplus:.3f}; CQR {r.cqr_cvplus:.3f}; group-weighted CV+ {r.cvplus_gw:.3f}")
    # 2. m* and the exact exchangeable law
    M = R.csv("phase05_v1", "report", "phase5_mstar.csv")
    M = M[(M.scheme == "one_per_group") & (M.method == "split")]
    S = R.csv("phase05_v1", "report", "phase5_summary.csv")
    S = S[(S.null.astype(str) == "False") & (S.scheme == "one_per_group") & (S.method == "split")]
    L.append("## Few-shot budget m* (one per composition, split; phase5_mstar.csv, phase5_summary.csv)")
    for m in (9, 10, 20, 30):
        k = math.ceil((1 - ALPHA) * (m + 1) - 1e-9)
        L.append(f"* exact exchangeable P(coverage < 0.80) at m = {m}: Beta({k}, {m + 1 - k}) cdf(0.80) = "
                 f"{Beta(k, m + 1 - k).cdf(0.8):.4f}")
    L.append(f"* m* counts: {M.m_star.value_counts().sort_index().to_dict()}")
    for _, r in M[M.m_star <= 10].iterrows():
        x = S[(S.design == r.design) & (S.heldout == r.heldout) & (S.target == r.target) & (S.m == r.m_star)].iloc[0]
        L.append(f"* m* = {int(r.m_star)}: {r.heldout} ({r.design}) {r.target}: mean coverage {x.mean_cov:.3f}, "
                 f"P(cov<0.80) {x.p_below:.3f} over {int(x.n_draws)} draws "
                 f"(Monte Carlo SE {math.sqrt(x.p_below * (1 - x.p_below) / x.n_draws):.3f})")
    G40 = S[S.m == 40][["heldout", "design", "G"]].drop_duplicates()
    L.append(f"* composition groups left unlabelled at m = 40: {int((G40.G - 40).min())} to {int((G40.G - 40).max())}")
    # 3. Fig. 2e-g: infinite one-per-composition intervals
    C = R.csv("phase02_v1", "post1", "cluster_mondrian_by_run.csv")
    C = C[np.isclose(C.alpha, ALPHA)]
    L.append("## Fig. 2e-g (phase02 post1 cluster_mondrian_by_run.csv, alpha = 0.10)")
    for (t, l), g in C.groupby(["target", "lattice"]):
        ninf = int((~np.isfinite(g.single_sub_width_median)).sum())
        if ninf:
            cov_inf = g[~np.isfinite(g.single_sub_width_median)].single_sub_cov_group
            L.append(f"* {t} {l}: {ninf} of {len(g)} splits with an infinite interval (coverage in those splits "
                     f"{cov_inf.min():.3f} to {cov_inf.max():.3f}); excluded from the width ratio of panel g")
    # 4. hierarchical jackknife+
    L.append("## Hierarchical jackknife+ (phase08 hjplus/<target>_hj_o*.csv)")
    for t in ("formation", "bandgap"):
        H = R.many(os.path.join("phase08_v1", "hjplus", f"{t}_hj_o*.csv"))
        L.append(f"* {t}: {H.outer.nunique()} outer folds (repeat {", ".join(str(int(v)) for v in sorted(H.rep.unique()))}); leave-one-group-out "
                 f"models per fold K = {int(H.n_cal_groups.min())} to {int(H.n_cal_groups.max())}; rare-group rows "
                 f"in every model: {int(H.n_rare.min())}")
    # 5. Fd-3m band-gap MAE on two structure sets
    A = R.csv("phase02_v1", "report", "phase2_loso_all.csv")
    a = A[(A.target == "bandgap") & (A.heldout == "Fd-3m") & (A.method == "cvplus_lattice") & (A.group == "heldout")
          & np.isclose(A.alpha, ALPHA)].iloc[0]
    x = S[(S.heldout == "Fd-3m") & (S.target == "bandgap") & (S.design == "loso") & (S.m == 20)].iloc[0]
    L.append("## Fd-3m band-gap MAE")
    L.append(f"* all {int(a.n)} structures (phase2_loso_all.csv): {a.mae:.3f} eV; the {int(x.n_test)} structures left "
             f"unlabelled at m = 20, mean over draws (phase5_summary.csv mae_raw): {x.mae_raw:.3f} eV; after "
             f"subtracting the estimated offset: {x.mae_offset:.3f} eV")
    # 6. detection rules
    L.append("## Detection rules (phase04 phase4_decisions.json; phase08 phase6_decisions_v8.json)")
    d4 = R.json("phase04_v1", "report", "phase4_decisions.json")
    for t in ("bandgap", "formation"):
        h = d4[t]["H4_detail"]
        L.append(f"* NOMAD {t}: best distance AUROC {h['best_distance']:.3f}; minus width {h['diff']:.3f} "
                 f"(95% CI {h['diff_lo']:.3f} to {h['diff_hi']:.3f}); H4 supported {d4[t]['H4_supported']}; "
                 f"every score < 0.70 (G4) {d4[t]['G4_triggered']}")
    d8 = R.json("phase08_v1", "report", "phase6_decisions_v8.json")
    for t in ("formation", "bandgap"):
        h = d8[t]["H4J"]
        L.append(f"* JARVIS-DFT {t}: best distance ({h['detail']['best_distance_score']}) AUROC "
                 f"{h['detail']['best_distance']:.3f}; minus width {h['detail']['diff']:.3f} (95% CI "
                 f"{h['detail']['diff_lo']:.3f} to {h['detail']['diff_hi']:.3f}); supported {h['H4J_supported']}; "
                 f"every score < 0.70 {h['G4J_triggered']}")
    # 7. refit without Fd-3m: MAE and coverage of each held-out space group
    B = R.csv("phase02_v1", "report", "phase2_l2o_all.csv")
    L.append("## Held-out space groups: same models without Fd-3m in calibration vs refit without Fd-3m (CV+)")
    for t in ("bandgap", "formation"):
        for h in ORDER[:-1]:
            q = lambda D, m: D[(D.target == t) & (D.heldout == h) & (D.method == m) & (D.group == "heldout")  # noqa: E731
                               & np.isclose(D.alpha, ALPHA)].iloc[0]
            a1, a2, b = q(A, "cvplus_lattice"), q(A, "cvplus_lattice_noFd3m_cal"), q(B, "cvplus_lattice")
            L.append(f"* {t} {h}: MAE {a1.mae:.3f} -> {b.mae:.3f} after refitting; coverage {a1.coverage:.3f} "
                     f"(with Fd-3m), {a2.coverage:.3f} (calibration without Fd-3m), {b.coverage:.3f} (refit)")
    return L


def _md(df: pd.DataFrame) -> str:
    out = df.copy()
    for c in out.columns:
        if out[c].dtype.kind == "f":
            out[c] = out[c].map(f3)
    head = "| " + " | ".join(map(str, out.columns)) + " |"
    sep = "|" + "---|" * len(out.columns)
    body = ["| " + " | ".join(map(str, r)) + " |" for r in out.itertuples(index=False)]
    return "\n".join([head, sep] + body)


def run_sitables10(cfg) -> dict:
    root = cfg["paths"]["drive_root"]
    if not os.path.isdir(root):
        raise FileNotFoundError(f"Drive folder not found: {root}. Mount Drive first.")
    out = os.path.join(root, cfg.get("sitables10", {}).get("out_dir", "si_tables_v10"))
    if os.path.isdir(out) and os.listdir(out):
        raise SystemExit(f"[sitables10] {out} already exists and is not empty; nothing was overwritten.")
    os.makedirs(out, exist_ok=True)
    R = Reader(root)
    tabs = {"S4f_nomad_interval_score": table_s4f(R), "S7d_nomad_fewshot_random_and_large_m": table_s7d(R),
            "S11e_jarvis_interval_score": table_s11e(R)}
    md = [f"# Supplementary tables v10 (created {datetime.now(timezone.utc).isoformat(timespec='seconds')})", ""]
    for name, df in tabs.items():
        df.to_csv(os.path.join(out, name + ".csv"), index=False)
        md += [f"## {name}", "", _md(df), ""]
        print(f"[sitables10] {name}: {df.shape[0]} rows", flush=True)
    with open(os.path.join(out, "SI_TABLES_v10.md"), "w") as fh:
        fh.write("\n".join(md))
    ch = checks(R)
    with open(os.path.join(out, "CHECKS_v10.md"), "w") as fh:
        fh.write("# Checks behind the revised text (v10)\n\n" + "\n".join(ch) + "\n")
    outside = [p for p in R.used if not p.startswith(R.root + os.sep)]
    man = dict(created_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), tables=list(tabs),
               inputs_sha256=R.used, inputs_outside_root=outside)
    with open(os.path.join(out, "SITABLES10_MANIFEST.json"), "w") as fh:
        json.dump(man, fh, indent=2)
    print(f"[sitables10] done: {len(R.used)} input files read -> {out}", flush=True)
    print("\n".join(ch), flush=True)
    return man
