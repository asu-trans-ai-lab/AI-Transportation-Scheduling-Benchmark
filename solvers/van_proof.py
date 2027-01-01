"""Proves that no plan for the vans is better, in a form that anybody can check without a solver (pip install highspy).

    python solvers/van_proof.py metro-13-vehicle-station results/answers/metro-13-vehicle-station--highs.csv proof.json.gz
    python grade.py bound metro-13-vehicle-station proof.json.gz

Prices alone prove less than the best value. Two classic ideas close the rest, for one train after the other:

    cuts     of three riders, at most one van carries two or more
    cases    two riders share a van, or they do not; every case is split again until its prices reach the value

The file holds the cuts, the tree of cases, and the prices of every last case.
"""
import csv
import gzip
import itertools
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path

import highspy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "judge"), str(ROOT / "models")]
import bound                                                                                           # noqa: E402
import write                                                                                           # noqa: E402

INF, NONE = highspy.kHighsInf, np.array([], dtype=np.int32)


class Train:
    def __init__(self, names, costs, table, riders, goal):
        """table: riders x tours, 1 if the tour picks up the rider; goal: every case must get above it"""
        self.names, self.A, self.riders, self.goal, self.cuts, self.leaves = names, table, riders, goal, [], 0
        self.triples = np.array(list(itertools.combinations(range(len(riders)), 3)))
        self.h = highspy.Highs()
        for k, v in dict(output_flag=False, threads=1).items():
            self.h.setOptionValue(k, v)
        for _ in riders:
            self.h.addRow(1, 1, 0, NONE, NONE.astype(float))
        for j, c in enumerate(costs):
            at = np.flatnonzero(table[:, j]).astype(np.int32)
            self.h.addCol(c, 0, 1, len(at), at, np.ones(len(at)))
        for i in range(len(riders)):                                    # a rider may stay behind at a high cost: every case can be solved
            self.h.addCol(1000.0, 0, INF, 1, np.array([i], dtype=np.int32), np.ones(1))

    def solve(self, cases):
        """riders, then cuts, then the cases as rows"""
        h, m = self.h, len(self.riders)
        if h.getNumRow() > m:
            h.deleteRows(h.getNumRow() - m, np.arange(m, h.getNumRow(), dtype=np.int32))
        for t in self.cuts:
            at = np.flatnonzero(self.A[list(t)].sum(0) >= 2).astype(np.int32)
            h.addRow(-INF, 1, len(at), at, np.ones(len(at)))
        for i, j, together in cases:
            at = np.flatnonzero(self.A[i] * self.A[j]).astype(np.int32)
            h.addRow(1 if together else -INF, INF if together else 0, len(at), at, np.ones(len(at)))
        h.run()
        s = h.getSolution()
        return h.getInfo().objective_function_value, np.array(s.col_value[:len(self.names)]), s.row_dual

    def prove(self, cases):
        while True:
            value, x, prices = self.solve(cases)
            if value > self.goal:
                break
            on = np.flatnonzero(x > 1e-7)
            two = (self.A[self.triples[:, 0]][:, on] + self.A[self.triples[:, 1]][:, on] + self.A[self.triples[:, 2]][:, on] >= 2) @ x[on]
            new = [tuple(int(i) for i in self.triples[k]) for k in np.argsort(-two)[:30] if two[k] > 1.05]
            new = [t for t in new if t not in self.cuts]
            if not new:
                break
            self.cuts += new
        if value > self.goal:
            self.leaves += 1
            m, c = len(self.riders), len(self.cuts)
            p = [round(v, 6) for v in prices]
            return {"rows": {self.riders[i]: p[i] for i in range(m) if p[i]}, "cuts": {str(i): p[m + i] for i in range(c) if p[m + i]}, "cases": p[m + c:]}
        share = (self.A * x) @ self.A.T
        np.fill_diagonal(share, 0)
        far = np.abs(share - np.round(share))
        i, j = map(int, np.unravel_index(np.argmax(far), far.shape))
        assert far[i, j] > 1e-6, "a whole plan below the goal: the value is not the best one"
        return {"together": [self.riders[i], self.riders[j]], "no": self.prove([*cases, (i, j, False)]), "yes": self.prove([*cases, (i, j, True)])}


def main():
    name, plan, out = sys.argv[1:4]
    start = time.time()
    rows, columns = bound.read(write.file(name))
    order = list(dict.fromkeys(r["train"] for r in csv.DictReader(open(ROOT / "tests" / name / "minutes.csv", encoding="utf-8"))))
    best, chosen = defaultdict(int), defaultdict(list)
    for r in csv.DictReader(open(plan, encoding="utf-8")):
        chosen[order.index(r["train"]) + 1, r["tour"]].append((int(r["position"]), int(r["rider"])))
    groups = {(k.split("_")[1], frozenset(k.split("_")[2:])): c[0] for k, c in columns.items()}
    for (n, _), stops in chosen.items():
        best[n] += int(groups[str(n), frozenset(str(i) for _, i in stops)])
    parts = []
    for n in sorted(best):
        riders = [r for r in rows if r.startswith(f"rider_{n}_")]
        names = [k for k in columns if k.startswith(f"t_{n}_")]
        table = np.array([[1 if r in columns[k][3] else 0 for k in names] for r in riders])
        t = Train(names, [float(columns[k][0]) for k in names], table, riders, best[n] - 1 + 1e-4)
        tree = t.prove([])
        parts.append({"rows": riders, "cuts": [{riders[i]: "1/2" for i in c} for c in t.cuts], "tree": tree})
        print(f"train {n}: {best[n]} minutes, {len(t.cuts)} cuts, {t.leaves} cases, {time.time() - start:.1f} s", flush=True)
    with gzip.open(out, "wt", encoding="utf-8") as f:
        json.dump({"model": name, "parts": parts}, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
