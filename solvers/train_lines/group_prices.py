"""Lower bounds for groups of trains on one line, from small groups to the whole line. Called by solvers/train_groups.py.
Small groups of trains that follow each other are solved to the optimum first, with CP-SAT. Every optimum is a proven price on the whole group:
trains a to b wait at least v minutes together, whatever the others do. Larger groups use the prices of the smaller groups inside them.

    python group_prices.py LINE_FOLDER WORK_FOLDER SECONDS WORKERS     goes on where the last call stopped; WORK_FOLDER/NAME.cut holds the prices, NAME.csv the best timetable
"""
import csv, math, sys, os, time, configparser, json
from ortools.sat.python import cp_model
d, work, budget, wk = sys.argv[1].rstrip('/'), sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); t00 = time.time(); name = os.path.basename(d)
L = list(csv.DictReader(open(d + '/input_link.csv'))); T = list(csv.DictReader(open(d + '/input_train_info.csv'))); ini = configparser.ConfigParser(); ini.read(d + '/FTSettings.ini'); H = int(ini['lagrangian']['SafetyHeadway'])
mile = {1: 0.0}
for l in L: mile[int(l['to'])] = mile[int(l['from'])] + float(l['length'])
inner = [int(l['to']) for l in L[:-1]]; berth = {min(inner, key=lambda n: abs(mile[n] - 20 * k)) for k in range(1, int(mile[int(L[-1]['to'])] // 20) + 1)}
T.sort(key=lambda t: (int(float(t['entry'])), t['train_id'])); N = len(T); ix = {t['train_id']: i for i, t in enumerate(T)}; LK = []; P = []
for t in T:
    o, e, up = int(t['origin']), int(t['dest']), int(t['dir']) == 1; ls = [l for l in L if min(o, e) <= int(l['from']) and int(l['to']) <= max(o, e)]; ls = ls if up else ls[::-1]; LK.append(ls)
    P.append([max(1, math.ceil(60 * float(l['length']) / (float(l['speed_ft'] if up else l['speed_tf']) * float(t['speed_mult'])))) for l in ls])
stops = [[k for k, l in enumerate(ls[:-1]) if (int(l['to']) if int(T[i]['dir']) == 1 else int(l['from'])) in berth] for i, ls in enumerate(LK)]
free = sum(map(sum, P)); runs = []; cur = []
for l in L:
    if int(l['capacity']) == 1: cur.append(int(l['from']))
    if int(l['capacity']) != 1 or int(l['to']) in berth or l is L[-1]:
        if cur: runs.append(cur)
        cur = []
cutf, bestf, stf = f'{work}/{name}.cut', f'{work}/{name}.csv', f'{work}/{name}.json'; os.makedirs(work, exist_ok=True)
C = {}
if os.path.exists(cutf):
    for z in open(cutf): a, b, v = map(int, z.split()[:3]); C[a, b] = max(C.get((a, b), 0), v)
S0 = json.load(open(stf)) if os.path.exists(stf) else {'done': {}, 'log': [], 'spent': 0}
def read_tt(f):
    dep = {}
    for z in csv.DictReader(open(f)): dep.setdefault(ix[z['train_id']], []).append((int(z['index']), int(z['entry']), int(z['exit'])))
    for v in dep.values(): v.sort()
    return dep
def cost(dep): return sum(v[-1][1] + P[i][-1] - int(float(T[i]['entry'])) - sum(P[i]) for i, v in dep.items())
best = read_tt(bestf) if os.path.exists(bestf) else None
def part(a, b):
    V = [0] * (b - a + 2)
    for e in range(a, b + 1): V[e - a + 1] = max([V[e - a]] + [V[x - a] + v for (x, y), v in C.items() if y == e and x >= a])
    return V[b - a + 1]
def first(i, j, r):   # 1 if train i runs over the single-track run r before train j in the best timetable
    b0 = r[0]; k = [k for k, l in enumerate(LK[i]) if int(l['from']) == b0][0]; h = [k for k, l in enumerate(LK[j]) if int(l['from']) == b0][0]; return int(best[i][k][1] < best[j][h][1])
def solve(a, b, lim, loose=None):   # loose: trains that may change their order; all orders between other trains stay as in the best timetable
    global best
    G = range(a, b + 1); m = cp_model.CpModel(); use = {}; own = {}; dep = {}
    for i in G:
        e0 = int(float(T[i]['entry'])); x = m.NewIntVar(e0, e0 + 1500, ''); own[i] = [x - e0]; dep[i] = [x]
        for k, l in enumerate(LK[i]):
            use.setdefault(int(l['from']), []).append((m.NewFixedSizeIntervalVar(x, P[i][k] + H, ''), i, x, P[i][k])); x = x + P[i][k]
            if k in stops[i]: y = m.NewIntVar(e0, e0 + 3500, ''); m.Add(y >= x); own[i].append(y - x); x = y; dep[i].append(y)
    for l in L:
        v = use.get(int(l['from']), []); c = int(l['capacity'])
        if c == 1: m.AddNoOverlap([q[0] for q in v])
        elif len(v) > c: m.AddCumulative([q[0] for q in v], [1] * len(v), c)
    for r in runs:
        at = [{q[1]: q for q in use.get(z, [])} for z in r]
        for i in G:
            for j in range(i + 1, b + 1):
                w = [(z[i], z[j]) for z in at if i in z and j in z]
                if w:
                    q = m.NewBoolVar('')
                    if loose is not None and i not in loose and j not in loose: m.Add(q == first(i, j, r))
                    for u, v in w: m.Add(v[2] >= u[2] + u[3] + H).OnlyEnforceIf(q); m.Add(u[2] >= v[2] + v[3] + H).OnlyEnforceIf(q.Not())
    tot = m.NewIntVar(part(a, b), 100000, ''); W = {i: m.NewIntVar(0, 5000, '') for i in G}
    for i in G: m.Add(W[i] == sum(own[i]))
    m.Add(tot == sum(W.values()))
    for (x, y), v in C.items():
        if x >= a and y <= b and (x, y) != (a, b): m.Add(sum(W[i] for i in range(x, y + 1)) >= v)
    if best:
        for i in G:
            for q, k in zip(dep[i], [0] + [z + 1 for z in stops[i]]): m.AddHint(q, best[i][k][1])
    m.Minimize(tot); S = cp_model.CpSolver(); S.parameters.max_time_in_seconds = lim; S.parameters.num_workers = wk; r = S.Solve(m); ok = r in (cp_model.OPTIMAL, cp_model.FEASIBLE); lb = math.ceil(S.BestObjectiveBound() - 1e-6)
    if ok and (a, b) == (0, N - 1) and (best is None or S.ObjectiveValue() < cost(best)):
        f = open(bestf, 'w'); f.write('train_id,index,resource,entry,exit\n')
        for i in G:
            z = 0; x = S.Value(dep[i][0])
            for k, l in enumerate(LK[i]):
                s = x; x += P[i][k]
                if k in stops[i]: z += 1; x = S.Value(dep[i][z])
                f.write(f"{T[i]['train_id']},{k},L{l['from']}-{l['to']},{s},{x}\n")
        f.close(); best = read_tt(bestf)
    return (int(S.ObjectiveValue()) if ok else None), lb, r == cp_model.OPTIMAL
print(name, 'trains', N, 'free running', free, 'best delay', cost(best) if best else None, 'partition lower bound', part(0, N - 1), flush=True)
if os.environ.get('LNS'):   # improve the timetable: free a few trains at a time
    import random
    g = random.Random(int(os.environ.get('LNS'))); it = 0; c0 = cost(best)
    while time.time() - t00 < budget - 12:
        k = g.randint(5, 10); a = g.randint(0, N - k) if g.random() < .6 else None; lo = set(range(a, a + k)) if a is not None else set(g.sample(range(N), k)); solve(0, N - 1, 8, lo); it += 1
        if cost(best) < c0: c0 = cost(best); print(f'  {time.time() - t00:.0f}s round {it}: {c0}', flush=True)
    print('LNS', name, 'rounds', it, 'best', c0, flush=True); sys.exit()
sizes = [s for s in (4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 28, 32, 36, 40, 44, 48, 56, 64, 72, 80, 88) if s < N] + [N]; per = float(os.environ.get('PER', 25)); frm = int(os.environ.get('MINSIZE', 4)); skip = int(os.environ.get('MAXOPEN', 3))
for s in sizes:
    if s < frm: continue
    nopen = 0
    for a in range(0, N - s + 1, 1 if s < 10 else 2):
        b = a + s - 1; key = f'{a}-{b}'; left = budget - (time.time() - t00)
        if S0['done'].get(key) or (s < N and nopen >= skip): continue
        if left < 6: break
        t1 = time.time(); u, lb, ok = solve(a, b, min(left - 4, per if s < N else 1e9)); C[a, b] = max(C.get((a, b), 0), lb); S0['done'][key] = ok or (s < N and float(S0.get('per', 0)) >= per); nopen += not ok
        S0['log'].append([a, b, u, lb, ok, round(time.time() - t1, 1)]); open(cutf, 'w').write(''.join(f'{x} {y} {v}\n' for (x, y), v in sorted(C.items()) if v))
        if s >= 10 or not ok: print(f'  trains {a}..{b}: {"optimum" if ok else "open"} {lb} {u} {time.time() - t1:.1f}s', flush=True)
S0['spent'] += time.time() - t00; json.dump(S0, open(stf, 'w'))
lb = max(part(0, N - 1), C.get((0, N - 1), 0)); c = cost(best) if best else None
print('CLIMB', name, 'lower bound', lb, 'upper bound', c, 'PROVED' if c is not None and lb >= c else 'open', 'seconds so far', round(S0['spent']), flush=True)
