"""An example of an own model instead of the model file: the yard test as a constraint program (OR-Tools CP-SAT, pip install ortools).

    python grade.py solver solvers/yard_constraints.py metro-09-track-yard --seconds 120

It is called as   python yard_constraints.py TEST_FOLDER ANSWER.csv SECONDS   and prints its lower bound.
"""
import csv
import json
import sys
from pathlib import Path

from ortools.sat.python import cp_model

folder, answer, seconds = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])
test = json.loads((folder / "test.json").read_text(encoding="utf-8"))
if test["judge"] != "yard":
    sys.exit("this program knows the yard question only")
c = {k: v["value"] for k, v in test["numbers"].items()}
A, D, K = ([{k: int(v) if v.isdigit() else v for k, v in r.items()} for r in csv.DictReader(open(folder / f"{f}.csv", encoding="utf-8"))] for f in ("arrival", "departure", "track"))

M = cp_model.CpModel()
leaves = [{j: M.NewBoolVar("") for j, d in enumerate(D) if (d["yard"], d["cars"]) == (a["yard"], a["cars"])} for a in A]
stands = [{k: M.NewBoolVar("") for k, t in enumerate(K) if t["yard"] == a["yard"] and t["cars"] >= a["cars"]} for a in A]
outside, used = [M.NewBoolVar("") for _ in A], [M.NewBoolVar("") for _ in K]
goes = [M.NewIntVar(1440, 4320, "") for _ in A]
for i, a in enumerate(A):
    M.AddExactlyOne(leaves[i].values())
    M.AddExactlyOne([*stands[i].values(), outside[i]])
    M.Add(goes[i] == sum((D[j]["minute"] + 1440) * x for j, x in leaves[i].items()))
    M.Add(goes[i] - a["minute"] >= c["shortest_stay_minutes"]).OnlyEnforceIf(outside[i].Not())
for j in range(len(D)):
    M.AddExactlyOne(x[j] for x in leaves if j in x)
for k, t in enumerate(K):
    M.Add(sum(a["cars"] * s[k] for a, s in zip(A, stands) if k in s) <= t["cars"] * used[k])
    for i, a in enumerate(A):
        for j, b in enumerate(A):
            if k in stands[i] and k in stands[j] and a["minute"] < b["minute"]:                        # a came first, so it does not leave first
                M.Add(goes[j] <= goes[i]).OnlyEnforceIf([stands[i][k], stands[j][k]])
M.Minimize(sum(used) + c["value_of_a_train_without_a_track"] * sum(outside))
S = cp_model.CpSolver()
S.parameters.max_time_in_seconds, S.parameters.num_workers = .95 * seconds, 4
state = S.Solve(M)
print(S.StatusName(state), S.ObjectiveValue(), "lower bound", S.BestObjectiveBound())
with open(answer, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("arrival_id", "track", "departure_id"))
    for i, a in enumerate(A):
        w.writerow((a["arrival_id"], next((K[k]["track"] for k, x in stands[i].items() if S.Value(x)), ""), next(D[j]["departure_id"] for j, x in leaves[i].items() if S.Value(x))))
