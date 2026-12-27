"""Symmetry of the NOMAD 2018 training structures: does the space-group label describe the structure?

For each of the 2,400 training structures, spglib finds the space group twice: with the real species, and with
all cations (Al, Ga, In) treated as one species, which leaves only the parent lattice. The script prints, per
space-group label, how often each of the two agrees with the label.

  git clone --depth 1 https://github.com/csutton7/nomad_2018_kaggle_dataset /tmp/nomad2018
  pip install spglib numpy
  python tools/check_nomad_symmetry.py --data /tmp/nomad2018

--data is a folder that holds train.csv and train/<id>/geometry.xyz (the layout of the dataset repository).
Result with spglib 2.8.0 (identical at symprec 0.01, 0.1 and 0.3 Angstrom):
  real species = label for 23 of 2,400 structures (11 of the 2,387 with more than one cation species);
  cations merged = label for all C2/m, Pna2_1, R-3c and Ia-3 structures, 351 of 353 P6_3/mmc, 0 of 393 Fd-3m.
"""
import argparse, collections, csv, hashlib, os
import numpy as np
import spglib

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
ap.add_argument("--symprec", type=float, nargs="+", default=[0.01, 0.1, 0.3])
a = ap.parse_args()

csv_path = os.path.join(a.data, "train.csv")
print("train.csv SHA-256", hashlib.sha256(open(csv_path, "rb").read()).hexdigest()[:12],
      "(the paper used 2be6168b578c); spglib", spglib.__version__)
rows = list(csv.DictReader(open(csv_path)))
Z = {"Al": 13, "Ga": 31, "In": 49, "O": 8}


def read(i):
    lat, pos, sp = [], [], []
    for line in open(os.path.join(a.data, "train", i, "geometry.xyz")):
        t = line.split()
        if t and t[0] == "lattice_vector":
            lat.append([float(v) for v in t[1:4]])
        elif t and t[0] == "atom":
            pos.append([float(v) for v in t[1:4]])
            sp.append(t[4])
    lat = np.array(lat)
    frac = np.linalg.solve(lat.T, np.array(pos).T).T % 1.0
    return lat, frac, sp


def number(cell, tol):
    d = spglib.get_symmetry_dataset(cell, symprec=tol)
    return d.number if d is not None else None


for tol in a.symprec:
    out = []
    for r in rows:
        lat, frac, sp = read(r["id"])
        real = number((lat, frac, [Z[s] for s in sp]), tol)
        merged = number((lat, frac, [8 if s == "O" else 13 for s in sp]), tol)
        mixed = len({s for s in sp if s != "O"}) > 1
        out.append((int(r["spacegroup"]), real, merged, mixed, sp.count("O"), len(sp) - sp.count("O")))
    n_mixed = sum(o[3] for o in out)
    print(f"\nsymprec {tol}: real species = label {sum(o[1] == o[0] for o in out)} of {len(out)}; "
          f"mixed-cation structures whose space group differs from the label: "
          f"{sum(o[1] != o[0] for o in out if o[3])} of {n_mixed}")
    print("  label  n    real=label  merged=label  cells (cations, O)      merged space groups when not the label")
    for lab in sorted({o[0] for o in out}):
        g = [o for o in out if o[0] == lab]
        cells = collections.Counter((o[5], o[4]) for o in g)
        other = collections.Counter(o[2] for o in g if o[2] != lab).most_common(4)
        print(f"  {lab:5d} {len(g):4d} {sum(o[1] == lab for o in g):10d} {sum(o[2] == lab for o in g):13d}  "
              f"{dict(cells)!s:24s} {other}")
