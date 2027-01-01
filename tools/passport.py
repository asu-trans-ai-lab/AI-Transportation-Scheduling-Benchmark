"""A passport for every test: what a good test library records besides the gap. Writes results/passport.csv.

    pip install highspy scipy
    python tools/passport.py             every test that has a model (about 20 minutes)
    python tools/passport.py TEST ...    some of them, printed only
    python tools/passport.py --new       only tests that are not in the file yet

The questions follow the paper on MIPLIB 2017 (Gleixner et al. 2021, https://doi.org/10.1007/s12532-020-00194-3): size, kinds of variables and of
constraints (its Table 5), range of the numbers, blocks that come apart when some constraints are taken out (its Section 4.5), the linear program alone,
and the search nodes of one solver in one minute with one thread. Two things differ from the paper: the model is taken as it is written, without any
presolve, and the blocks are found by our own simple search over the kinds of constraints.
"""
import csv, gzip, itertools, json, multiprocessing, queue, sys, tempfile, time                                                       # noqa: E401
from pathlib import Path

import highspy
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "judge"), str(ROOT / "models")]
import write                                                                                           # noqa: E402

CATALOG = {t["name"]: t for t in json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["tests"]}
INF = 1e29


def load(path, **options):
    h = highspy.Highs()
    for key, value in {"output_flag": False, "threads": 1, **options}.items():
        h.setOptionValue(key, value)
    h.readModel(str(path))
    return h


def classes(A, lo, up, kind, xl, xu):
    """The 17 kinds of constraints of Table 5 in the paper, the first that fits."""
    out = []
    binary = (kind == 1) & (xl >= 0) & (xu <= 1); integer = kind == 1
    isint = lambda v: np.all(np.abs(v - np.round(v)) < 1e-9)
    for i in range(A.shape[0]):
        s, e = A.indptr[i], A.indptr[i+1]; j, a = A.indices[s:e], A.data[s:e]; l, u = lo[i], up[i]; n = e - s
        eq = l == u; one = (l > -INF) != (u < INF)
        if n == 0: c = 'empty'
        elif l <= -INF and u >= INF: c = 'free'
        elif n == 1: c = 'singleton'
        elif n == 2 and eq: c = 'aggregation'
        elif n == 2 and abs(a[0] + a[1]) < 1e-12 and one and kind[j[0]] == kind[j[1]]: c = 'precedence'
        elif n == 2 and one and binary[j].any(): c = 'variable bound'
        else:
            b = binary[j]
            if b.all():
                same = np.all(np.abs(a - a[0]) < 1e-12)
                if same:
                    r = (u if (eq or u < INF) else l) / a[0]
                    less = (u < INF) == (a[0] > 0)
                    if eq: c = 'set partitioning' if abs(r - 1) < 1e-9 else 'cardinality'
                    elif one and less: c = 'set packing' if abs(r - 1) < 1e-9 else 'invariant knapsack'
                    elif one and abs(r - 1) < 1e-9: c = 'set covering'
                    elif one: c = 'invariant knapsack'
                    else: c = 'general linear'
                elif one:
                    # a_i x_i <= b with positive whole numbers, after turning round variables with a minus sign
                    c = 'set covering' if set(np.abs(a)) == {1.0} and ((l if l > -INF else -u) + (np.sum(a < 0) if l > -INF else np.sum(a > 0))) == 1 else 'knapsack' if isint(a) else 'mixed binary'
                elif eq: c = 'equation knapsack' if isint(a) else 'mixed binary'
                else: c = 'general linear'
            elif integer[j].all() and one and isint(a): c = 'integer knapsack'
            elif (b | (kind[j] == 0)).all() and (one or eq): c = 'mixed binary'
            else: c = 'general linear'
        out.append(c)
    return np.array(out)

def area(A, groups):
    """Blocks that come apart when some groups of constraints are taken out; the score of the paper (Section 4.5)."""
    m, n = A.shape; best = (0.0, 1, 0)
    names = list(dict.fromkeys(groups))
    for k in range(0, len(names)):
        for link in itertools.combinations(names, k):
            keep = ~np.isin(groups, link); mk = int(keep.sum())
            if not mk: continue
            B = A[keep].tocoo()
            g = csr_matrix((np.ones(len(B.data)), (B.row, B.col + mk)), shape=(mk + n, mk + n))
            _, lab = connected_components(g, directed=False)
            r = np.bincount(lab[:mk], minlength=lab.max() + 1); c = np.bincount(lab[mk:], minlength=lab.max() + 1)
            blocks = int((r > 0).sum())
            if blocks < 2: continue
            s = 1 - (float((r.astype(float) * c).sum()) + n * (m - mk)) / (m * n)
            if s > best[0]: best = (s, blocks, m - mk)
    return best


def relax(path, answer):
    """the model without whole numbers; models with more than 100,000 rows go to the interior point method, which is much quicker there"""
    h = load(path, solve_relaxation=True)
    if h.getLp().num_row_ > 100000:
        h.setOptionValue("solver", "ipm")
        h.setOptionValue("run_crossover", "off")
    clock = time.time()
    h.run()
    answer.put((h.getInfo().objective_function_value if "kOptimal" in str(h.getModelStatus()) else None, time.time() - clock))


def linear_program(path, limit=600):
    """the model without whole numbers, in a process of its own that ends after ten minutes"""
    answer = multiprocessing.Queue()
    process = multiprocessing.Process(target=relax, args=(path, answer))
    process.start()
    try:
        return answer.get(timeout=limit)
    except queue.Empty:
        return None, limit
    finally:
        process.terminate()
        process.join()


def passport(name, path):
    lp = load(path).getLp()
    m, n = lp.num_row_, lp.num_col_
    start, index, value = map(np.array, (lp.a_matrix_.start_, lp.a_matrix_.index_, lp.a_matrix_.value_))
    by_column = lp.a_matrix_.format_ == highspy.MatrixFormat.kColwise
    A = csr_matrix((value, index, start), shape=(n, m)).T.tocsr() if by_column else csr_matrix((value, index, start), shape=(m, n))
    lo, up, xl, xu = (np.array(x) for x in (lp.row_lower_, lp.row_upper_, lp.col_lower_, lp.col_upper_))
    kind = np.array([int(str(k).endswith("kInteger")) for k in lp.integrality_]) if len(lp.integrality_) else np.zeros(n, int)
    binary = (kind == 1) & (xl >= 0) & (xu <= 1)
    size = abs(A)
    largest = size.max(axis=1).toarray().ravel()
    smallest = np.array([size.data[s:e].min() if e > s else 1 for s, e in zip(size.indptr[:-1], size.indptr[1:])])
    cost = np.abs(np.array(lp.col_cost_))
    cost = cost[cost > 0]
    kinds = classes(A, lo, up, kind, xl, xu)
    names, count = np.unique(kinds, return_counts=True)
    blocks = area(A, kinds)
    lengths = np.diff(A.indptr)
    if len(set(lengths)) <= 6:
        blocks = max(blocks, area(A, lengths.astype(str)))
    linear, seconds = linear_program(path)
    search = load(path, time_limit=60.0, mip_rel_gap=0.0)
    search.run()
    best, info = CATALOG[name]["best"], search.getInfo()
    proven = info.objective_function_value if "kOptimal" in str(search.getModelStatus()) else info.mip_dual_bound if kind.any() else None
    return {"test": name, "rows": m, "columns": n, "entries": int(A.nnz), "binary": int(binary.sum()), "whole": int(kind.sum() - binary.sum()), "continuous": int((kind == 0).sum()),
            "constraints": "; ".join(f"{names[k]} {100 * count[k] / m:.0f}%" for k in np.argsort(-count) if count[k] / m >= 0.005),
            "largest_ratio_in_a_row": round(float((largest / smallest).max()), 1), "largest_ratio_in_the_goal": round(float(cost.max() / cost.min()), 1) if len(cost) else 1,
            "blocks": blocks[1], "linking_constraints": blocks[2], "block_score": round(blocks[0], 3),
            "linear_program": "" if linear is None else round(linear, 4), "linear_seconds": round(seconds, 1),
            "linear_gap_percent": "" if linear is None or not best else max(0, round(100 * (best - linear) / best, 1)),
            "search_nodes_one_minute": max(0, int(info.mip_node_count)), "lower_bound_one_minute": "" if proven is None or abs(proven) > INF else round(proven, 4), "ended": {"kOptimal": "closed", "kTimeLimit": "time limit"}.get(str(search.getModelStatus()).split(".")[-1], "other")}


if __name__ == "__main__":
    file = ROOT / "results" / "passport.csv"
    add = sys.argv[1:2] == ["--new"]
    old = [r for r in csv.DictReader(open(file, encoding="utf-8")) if r["test"] in CATALOG] if add and file.exists() else []
    have = {r["test"] for r in old}
    only = tuple(sys.argv[2:] if add else ())                             # --new BEGIN ...: only tests whose names begin like this
    wanted = [n for n, t in CATALOG.items() if t.get("model") and n not in have and (not only or n.startswith(only))] if add or not sys.argv[1:] else sys.argv[1:]
    rows = old
    with tempfile.TemporaryDirectory() as folder:
        for name in wanted:
            path = Path(folder) / f"{name}.mps"
            path.write_bytes(gzip.decompress(write.file(name).read_bytes()))
            rows.append(passport(name, path))
            print(json.dumps(rows[-1]), flush=True)
            path.unlink()
            if add or not sys.argv[1:]:
                with open(file, "w", newline="", encoding="utf-8") as f:
                    table = csv.DictWriter(f, rows[-1], restval="", lineterminator="\n")
                    table.writeheader()
                    table.writerows(sorted(rows, key=lambda r: list(CATALOG).index(r["test"])))
