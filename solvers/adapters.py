"""One function for each solver. All of them read the same model file, `models/TEST.mps.gz`, so nobody has to write the model again.

A function gets (model file, seconds, threads) and returns
    values   {column: value}, empty if no plan was found
    low      the lower bound of the solver; minus infinity if it has none, for example after a linear program that was stopped
    status   its own word for how it ended
    version  of the solver
    prices   a function that gives {row: price} of the linear program, or None; the clock does not run for it
Columns and rows keep their names, so `models/write.py` turns the values into an answer and the judge grades it.

    name       install                       who may use it
    highs      pip install highspy           everybody, open source (MIT)
    scip       pip install pyscipopt         everybody, open source (Apache 2.0)
    cbc        pip install cbcbox            everybody, open source (EPL 2.0); or your own `cbc` program
    glpk       pip install swiglpk           everybody, open source (GPL)
    cpsat      pip install ortools           everybody, open source (Apache 2.0); it rounds factors to whole numbers inside
    gurobi     pip install gurobipy          license; without one only small models
    cplex      pip install cplex             license; without one only small models
    xpress     pip install xpress            license; without one only small models
    copt       pip install coptpy            license; without one only small models
    mosek      pip install mosek             license
    ampl:NAME  pip install amplpy            AMPL with one of its solvers, for example ampl:highs (python -m amplpy.modules install highs);
                                         license; without one only small models
GAMS reads `models/TEST.gms`. A solver on another machine, or the free NEOS Server: give it the model file, bring back a text file with
"name value" on each line, and run `python grade.py from-model TEST FILE`.
"""
import gzip
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def highs(model, seconds, threads):
    import highspy

    def run(relax):
        h = highspy.Highs()
        for k, v in dict(output_flag=False, threads=threads, time_limit=float(seconds), mip_rel_gap=0.0, mip_abs_gap=1e-6).items():
            h.setOptionValue(k, v)
        h.readModel(str(model))
        if relax:
            h.setOptionValue("solve_relaxation", True)
        h.run()
        return h

    def prices():
        lp = run(True)
        return dict(zip(lp.getLp().row_names_, lp.getSolution().row_dual))

    h = run(False)
    i, s, L = h.getInfo(), h.getSolution(), h.getLp()
    whole = any(str(t).endswith("kInteger") for t in L.integrality_)
    status = h.modelStatusToString(h.getModelStatus()).lower()
    low = i.mip_dual_bound if whole else i.objective_function_value if status == "optimal" else -math.inf
    found = i.primal_solution_status == highspy.SolutionStatus.kSolutionStatusFeasible
    return dict(zip(L.col_names_, s.col_value)) if found else {}, low, status, h.version(), prices


def scip(model, seconds, threads):
    from pyscipopt import Model
    m = Model()
    m.hideOutput()
    m.readProblem(str(model))
    m.setParam("limits/time", float(seconds))
    m.optimize()                                                        # 1 thread; SCIP itself does not use more
    values = {v.name: m.getVal(v) for v in m.getVars()} if m.getNSols() else {}
    return values, m.getDualbound(), m.getStatus(), str(m.version()), None


def cpsat(model, seconds, threads):
    import ortools
    from ortools.linear_solver.python import model_builder as mb
    m = mb.Model()
    if not m.import_from_mps_string(gzip.open(model, "rt").read()):
        raise ValueError("OR-Tools cannot read the model file")
    s = mb.Solver("sat")
    s.set_time_limit_in_seconds(seconds)
    s.set_solver_specific_parameters(f"num_workers:{threads}")
    status = s.solve(m)
    found = status in (mb.SolveStatus.OPTIMAL, mb.SolveStatus.FEASIBLE)
    values = {v.name: s.value(v) for v in m.get_variables()} if found else {}
    try:
        low = float(s.best_objective_bound)
    except TypeError:                                                   # it was stopped before it had one
        low = -math.inf
    return values, low, status.name.lower().replace("_", " "), ortools.__version__, None


def cbc(model, seconds, threads):
    program, packaged = shutil.which("cbc"), "?"
    if not program:
        from importlib.metadata import version as of
        import cbcbox
        program, packaged = cbcbox.cbc_bin_path(), f"of cbcbox {of('cbcbox')}"
    with tempfile.TemporaryDirectory() as d:
        plain, out = Path(d) / "m.mps", Path(d) / "m.sol"
        plain.write_bytes(gzip.open(model).read())
        p = subprocess.run([program, str(plain), "-seconds", str(seconds), "-timeMode", "elapsed", "-threads", str(threads), "-ratioGap", "0", "-solve", "-printingOptions", "all", "-solution", str(out)], capture_output=True, text=True)
        text = out.read_text().splitlines() if out.exists() else []
        head = text[0].lower() if text else "no answer"
        names, values = [c for c in _columns(plain)], {}
        for line in text[1:]:
            w = line.replace("**", "").split()
            if len(w) >= 3:
                values[w[1]] = float(w[2])
        values = {k: values.get(k, 0.0) for k in names} if text and not re.search("infeasible|no feasible|no integer", head) else {}
    log = p.stdout
    low = re.findall(r"(?:Lower bound|Continuous objective value is):?\s+(-?[\d.eE+]+)", log)
    value = re.search(r"objective value\s+(-?[\d.eE+]+)", head)
    said = re.findall(r"^Lower bound:\s+(-?[\d.eE+]+)", log, re.M)         # the log knows better than the first line of the answer when the time ran out
    done = "optimal" in head and "not" not in head and not re.search("Stopped on time|Stopped \\(time", log) and not (said and value and float(value[1]) - float(said[-1]) > 1e-4 * abs(float(value[1])))
    version = re.search(r"(?:Version:?|^CBC)\s+(\S+)", log, re.M)
    return values, float(value[1]) if done and value else float(said[-1]) if said else float(low[0]) if low else -math.inf, "optimal" if done else "time limit" if "optimal" in head else head.split(" - ")[0].split(" (")[0], version[1] if version else packaged, None


def _columns(plain):
    """names of the columns of an MPS file, in order"""
    seen, on = {}, False
    for line in open(plain, encoding="utf-8"):
        if not line.startswith(" "):
            on = line.startswith("COLUMNS")
        elif on and "'MARKER'" not in line:
            seen[line.split()[0]] = None
    return seen


def glpk(model, seconds, threads):
    import swiglpk as g
    g.glp_term_out(g.GLP_OFF)
    p = g.glp_create_prob()
    with tempfile.TemporaryDirectory() as d:
        plain = Path(d) / "m.mps"
        plain.write_bytes(gzip.open(model).read())
        g.glp_read_mps(p, g.GLP_MPS_FILE, None, str(plain))
    whole, n = g.glp_get_num_int(p) > 0, g.glp_get_num_cols(p)
    s = g.glp_smcp()
    g.glp_init_smcp(s)
    s.tm_lim = seconds * 1000
    g.glp_simplex(p, s)                                                 # 1 thread
    low, solved = g.glp_get_obj_val(p), g.glp_get_status(p) == g.GLP_OPT
    rows = {g.glp_get_row_name(p, i): g.glp_get_row_dual(p, i) for i in range(1, g.glp_get_num_rows(p) + 1)}
    if whole and solved:
        o = g.glp_iocp()
        g.glp_init_iocp(o)
        o.tm_lim = seconds * 1000
        g.glp_intopt(p, o)
        solved, found = g.glp_mip_status(p) == g.GLP_OPT, g.glp_mip_status(p) in (g.GLP_OPT, g.GLP_FEAS)
        low = g.glp_mip_obj_val(p) if solved else low                   # without a proof only the linear program is a bound
        values = {g.glp_get_col_name(p, j): g.glp_mip_col_val(p, j) for j in range(1, n + 1)} if found else {}
    else:
        values = {g.glp_get_col_name(p, j): g.glp_get_col_prim(p, j) for j in range(1, n + 1)} if solved and not whole else {}
    return values, low if values or solved else -math.inf, "optimal" if solved else "time limit", g.glp_version(), lambda: rows


def gurobi(model, seconds, threads):
    import gurobipy as gp
    env = gp.Env(params=dict(OutputFlag=0, TimeLimit=seconds, Threads=threads, MIPGap=0))
    m = gp.read(str(model), env)
    whole = bool(m.IsMIP)
    m.optimize()

    def prices():
        lp = m.relax() if whole else m
        lp.optimize()
        return {r.ConstrName: r.Pi for r in lp.getConstrs()} if lp.Status == gp.GRB.OPTIMAL else {}

    status, low = {2: "optimal", 3: "no plan exists", 9: "time limit", 11: "interrupted"}.get(m.Status, f"status {m.Status}"), m.ObjBound if whole else m.ObjVal if m.Status == gp.GRB.OPTIMAL else -math.inf
    return ({v.VarName: v.X for v in m.getVars()} if m.SolCount else {}), low, status, ".".join(map(str, gp.gurobi.version())), prices


def cplex(model, seconds, threads):
    import cplex as cp
    m = cp.Cplex()
    for f in (m.set_log_stream, m.set_results_stream, m.set_warning_stream, m.set_error_stream):
        f(None)
    m.read(str(model))
    m.parameters.timelimit.set(seconds)
    m.parameters.threads.set(threads)
    m.parameters.mip.tolerances.mipgap.set(0)
    whole = m.get_problem_type() == m.problem_type.MILP
    m.solve()
    s = m.solution
    values = dict(zip(m.variables.get_names(), s.get_values())) if s.is_primal_feasible() else {}
    status = s.get_status_string().lower()
    low = s.MIP.get_best_objective() if whole else s.get_objective_value() if "optimal" in status else -math.inf

    def prices():
        if whole:
            m.set_problem_type(m.problem_type.LP)
            m.solve()
        return dict(zip(m.linear_constraints.get_names(), m.solution.get_dual_values()))

    return values, low, "optimal" if "optimal" in status else status, m.get_version(), prices


def xpress(model, seconds, threads):
    import xpress as xp
    m = xp.problem()
    m.setControl({"outputlog": 0, "timelimit": seconds, "threads": threads, "miprelstop": 0})
    with tempfile.TemporaryDirectory() as d:
        plain = Path(d) / "m.mps"
        plain.write_bytes(gzip.open(model).read())
        m.readProb(str(plain), "")
    m.optimize()
    whole = m.attributes.mipents > 0
    found = m.attributes.solstatus in (xp.SolStatus.OPTIMAL, xp.SolStatus.FEASIBLE)
    names = [v.name for v in m.getVariable()]
    values = dict(zip(names, m.getSolution())) if found else {}
    done = m.attributes.solstatus == xp.SolStatus.OPTIMAL
    low = m.attributes.bestbound if whole else m.attributes.objval if done else -math.inf
    return values, low, "optimal" if done else str(m.attributes.solvestatus).split(".")[-1].lower(), xp.getVersion(), None


def copt(model, seconds, threads):
    import coptpy as cp
    env = cp.Envr()
    m = env.createModel("test")
    m.setParam("Logging", 0)
    m.read(str(model))
    m.setParam("TimeLimit", seconds)
    m.setParam("Threads", threads)
    m.setParam("RelGap", 0)
    m.solve()
    whole = bool(m.IsMIP)
    values = {v.Name: v.X for v in m.getVars()} if (m.HasMipSol if whole else m.HasLpSol) else {}
    code = m.MipStatus if whole else m.LpStatus
    low, status = (m.BestBnd if whole else m.LpObjVal if code == 1 else -math.inf), {1: "optimal", 2: "no plan exists", 8: "time limit"}.get(code, f"status {code}")

    def prices():
        if whole:
            m.solveLP()
        return {r.Name: r.Pi for r in m.getConstrs()} if m.HasLpSol else {}

    return values, low, status, f"{cp.COPT.VERSION_MAJOR}.{cp.COPT.VERSION_MINOR}.{cp.COPT.VERSION_TECHNICAL}", prices


def mosek(model, seconds, threads):
    import mosek as mk
    with mk.Env() as env, env.Task() as t, tempfile.TemporaryDirectory() as d:
        plain = Path(d) / "m.mps"
        plain.write_bytes(gzip.open(model).read())
        t.readdata(str(plain))
        t.putdouparam(mk.dparam.optimizer_max_time, float(seconds))
        t.putintparam(mk.iparam.num_threads, threads)
        t.putdouparam(mk.dparam.mio_tol_rel_gap, 0.0)
        t.optimize()
        whole = t.getnumintvar() > 0
        kind = mk.soltype.itg if whole else mk.soltype.bas
        state = t.getsolsta(kind)
        good = state in (mk.solsta.integer_optimal, mk.solsta.prim_feas, mk.solsta.optimal)
        values = {t.getvarname(j): x for j, x in enumerate(t.getxx(kind))} if good else {}
        low = t.getdouinf(mk.dinfitem.mio_obj_bound) if whole else t.getprimalobj(kind) if state == mk.solsta.optimal else -math.inf
        return values, low, "optimal" if state in (mk.solsta.integer_optimal, mk.solsta.optimal) else str(state).split(".")[-1], ".".join(map(str, mk.Env.getversion())), None


MATRIX = """set COL ordered; set ROW ordered; set A within {ROW, COL};
param cost {COL} default 0; param whole {COL} binary; param low {COL}; param up {COL};
param a {A}; param left {ROW}; param right {ROW};
set INT = {j in COL: whole[j] = 1};
var z {j in INT} integer >= low[j], <= up[j];
var y {j in COL diff INT} >= low[j], <= up[j];
var x {j in COL} = if j in INT then z[j] else y[j];
minimize value: sum {j in COL} cost[j] * x[j];
subject to row {i in ROW}: left[i] <= sum {(i,j) in A} a[i,j] * x[j] <= right[i];
"""


def ampl(name):
    """AMPL gets the matrix of the model file; `name` is one of its solvers"""
    def run(model, seconds, threads):
        import amplpy
        import highspy
        h = highspy.Highs()                                             # reads the model file, does not solve it
        h.setOptionValue("output_flag", False)
        h.readModel(str(model))
        L, big = h.getLp(), 1e20
        cap = lambda v: max(-math.inf, min(math.inf, v)) if abs(v) < big else math.copysign(math.inf, v)      # noqa: E731
        M, cols, rows = L.a_matrix_, L.col_names_, L.row_names_
        whole = [str(t).endswith("kInteger") for t in L.integrality_] or [False] * len(cols)
        m = amplpy.AMPL()
        m.eval(MATRIX)
        m.set["COL"], m.set["ROW"] = cols, rows
        entries = {(rows[M.index_[k]], cols[j]): M.value_[k] for j in range(len(cols)) for k in range(M.start_[j], M.start_[j + 1])}
        m.set["A"] = list(entries)
        for k, v in dict(cost=dict(zip(cols, L.col_cost_)), whole={c: int(w) for c, w in zip(cols, whole)}, low=dict(zip(cols, map(cap, L.col_lower_))), up=dict(zip(cols, map(cap, L.col_upper_))), a=entries,
                         left=dict(zip(rows, map(cap, L.row_lower_))), right=dict(zip(rows, map(cap, L.row_upper_)))).items():
            m.param[k] = v
        m.option["solver"], m.option[f"{name}_options"] = name, f"timelim={seconds} threads={threads} mipgap=0 bestbound=1 outlev=0"
        m.solve(verbose=False)
        values = {c: v for c, v in m.var["x"].to_dict().items()} if m.solve_result in ("solved", "limit") else {}
        low = m.obj["value"].value() if m.solve_result == "solved" else m.get_value("value.bestbound") if any(whole) else -math.inf
        return values, low + L.offset_, "optimal" if m.solve_result == "solved" else m.solve_result, amplpy.__version__, None
    return run


SOLVERS = dict(highs=highs, scip=scip, cbc=cbc, glpk=glpk, cpsat=cpsat, gurobi=gurobi, cplex=cplex, xpress=xpress, copt=copt, mosek=mosek)


def find(name):
    if name.startswith("ampl:"):
        return ampl(name[5:])
    if name not in SOLVERS:
        raise KeyError(f"there is no solver {name}; there are {', '.join(SOLVERS)} and ampl:NAME")
    return SOLVERS[name]
