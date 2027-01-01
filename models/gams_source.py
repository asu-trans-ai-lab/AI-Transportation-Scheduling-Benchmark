"""Writes the tests as GAMS source: models/TEST.gms, complete in one file, data included. Python only.

    python models/gams_source.py            every test that has a model
    python models/gams_source.py TEST       1 test, also your own copy with other numbers

    gams models/road-17-control-rural-us60.gms            solves the linear program, then searches 60 seconds with whole numbers
    python grade.py from-model road-17-control-rural-us60 road-17-control-rural-us60.sol
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "judge"), str(Path(__file__).resolve().parent)]
import core                                                                                            # noqa: E402
import kinds                                                                                           # noqa: E402
import write                                                                                           # noqa: E402

HERE = Path(__file__).resolve().parent
MODEL = """
alias (p,r), (t,s);

* A move that starts at step s: is step t still in its clearance, or in the shortest green that follows?
set change(p,r)  'two different phases'
    node(p,t)    'phase p can be green at the start of step t with its shortest green served';
change(p,r) = not sameas(p,r);
node(p,t)   = ord(t) - 1 >= short0(p);

binary variables
    go(p)        'the plan starts with phase p'
    stay(p,t)    'phase p stays green in step t'
    move(p,r,t)  'phase p ends at the start of step t; then come the clearance and the shortest green of phase r';
positive variable
    queue(g,t)   'cars of lane group g that still wait after step t';
variable
    waiting      'seconds that all cars wait';

equations
    total        'the goal'
    start        'one phase is the first'
    path(p,t)    'Y: the light is one path through phases and time'
    fluid(g,t)   'X: Newell fluid queue at the stop line';

total.. waiting =e= step * sum((g,t), queue(g,t));

start.. sum(p, go(p)) =e= 1;

path(p,t)$node(p,t)..
    go(p)$(ord(t) - 1 = short0(p))
  + stay(p,t-1)$node(p,t-1)
  + sum((r,s)$(change(r,p) and node(r,s) and ord(s) + clear(r,p) + short(r,p) = ord(t)), move(r,p,s))
    =e=
    stay(p,t) + sum(r$change(p,r), move(p,r,t));

fluid(g,t)..
    queue(g,t) =g= queue(g,t-1) + come(g,t) - lanes(g) * (
        sum(p$(green(g,p) and ord(t) <= short0(p)), go(p))
      + sum(p$(green(g,p) and node(p,t)), stay(p,t))
      + sum((p,r,s)$(change(p,r) and node(p,s) and green(g,p) and green(g,r)
                     and ord(t) >= ord(s) and ord(t) < ord(s) + clear(p,r)), move(p,r,s))
      + sum((p,r,s)$(change(p,r) and node(p,s) and green(g,r)
                     and ord(t) >= ord(s) + clear(p,r) and ord(t) < ord(s) + clear(p,r) + short(p,r)), move(p,r,s)) );

queue.up(g,t) = sum(s$(ord(s) <= ord(t)), come(g,s));
queue.fx(g,t)$(ord(t) = card(t)) = 0;

model light / all /;
%SOLVE%
* ---- the plan: one line for each green
parameter ends(p,r,t) 'step in which phase p ends and phase r follows';
ends(p,r,t)$(change(p,r) and node(p,t) and move.l(p,r,t) > 0.5) = ord(t) - 1;
display waiting.l, light.objest, go.l, ends;

file out / plan.csv /;
put out 'phase,green_from,green_until' /;
scalar since / 0 /, now / 0 /;
loop(p$(go.l(p) > 0.5), now = ord(p));
loop((t,p,r)$(ends(p,r,t) and ord(t) - 1 + clear(p,r) < card(t)),
    put now:0:0 ',' (since*step):0:0 ',' (ends(p,r,t)*step):0:0 /;
    since = ends(p,r,t) + clear(p,r); now = ord(r) );
put now:0:0 ',' (since*step):0:0 ',' (card(t)*step):0:0 /;
putclose out;
"""


def signal(test):
    T, phases, groups, clear, short = kinds.signal_rules(test)
    say = {r["phase"]: r["serves"] for r in test.table("phase.csv")}
    lanes = test.table("lane_group.csv")
    quoted = lambda s: "'" + s.replace("'", "") + "'"
    out = [f"$title {test.name}: {test.about['title']}", "$ontext", *(f"{line}" for line in wrap(test.about["story"])), "",
           "The light walks through the phase-time network of Li, Mirchandani and Zhou (2015): a node is a phase and a time, an arc keeps the phase",
           "or changes it. A change takes the clearance and the shortest green of the next phase at once, so every path is a legal plan.",
           f"All times are in steps of {test.numbers['step_seconds']} seconds. Smaller is better. Test, rules and judge:",
           "https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark", "Written by models/gams_source.py from the tables of the test. MIT License.", "$offtext", "$offsymxref offsymlist offlisting", "$eolcom //", "$onlisting", "",
           "sets", "    p 'phases' /"] + [f"      {p} {quoted(say[p])}" for p in phases] + ["    /", f"    t 'steps' / 1*{T} /", "    g 'lane groups' /"]
    out += [f"      g{i} {quoted(' '.join((r['street'], r['heading'], r['turn'])))}" for i, r in enumerate(lanes, 1)] + ["    /;", "", f"scalar step 'seconds in a step' / {test.numbers['step_seconds']} /;", ""]
    out += ["parameter lanes(g) 'cars that can go in a step of green' / " + ", ".join(f"g{i} {g['lanes']}" for i, g in enumerate(groups, 1)) + " /;",
            "parameter short0(p) 'shortest green at the start, steps' / " + ", ".join(f"{p} {short[0, p]}" for p in phases) + " /;", ""]
    grid = lambda head, rows, cols, at: [head] + ["    " + " " * 6 + "".join(f"{c:>5}" for c in cols)] + [f"    {r:<6}" + "".join(f"{at(r, c):>5}" for c in cols) for r in rows] + [";", ""]
    names = [f"g{i}" for i in range(1, len(groups) + 1)]
    out += grid("table clear(*,*) 'clearance from the phase of the row to the phase of the column, steps'", phases, phases, lambda a, b: clear.get((a, b), 0))
    out += grid("table short(*,*) 'shortest green of the phase of the column after the phase of the row, steps'", phases, phases, lambda a, b: short.get((a, b), 0))
    out += grid("table green(*,*) '1: the lane group has green in this phase'", names, phases, lambda a, b: int(b in groups[int(a[1:]) - 1]["green_in"]))
    out += ["parameter come(g,t) 'cars that come in a step' /"]
    for i, g in enumerate(groups, 1):
        cells = [f"g{i}.{t + 1} {n}" for t, n in enumerate(g["come"]) if n]
        out += ["      " + ", ".join(cells[k:k + 10]) for k in range(0, len(cells), 10)]
    return "\n".join(out) + "\n    /;\n" + MODEL.replace("%SOLVE%", solve(test, "light", "waiting"))



def solve(test, model, goal):
    """the two steps that every source takes: the linear program, then a short search with whole numbers"""
    whole = test.about["judge"] not in ("hold", "driver_match")
    out = [f"option optcr = 0, reslim = 60;", f"{model}.limrow = 0; {model}.limcol = 0; {model}.solprint = 2;", f"scalar linear 'value of the linear program: no plan is below it';",
           f"solve {model} using {'rmip' if whole else 'lp'} minimizing {goal};", f"linear = {goal}.l;"]
    if whole:
        out += [f"solve {model} using mip minimizing {goal};", f"display linear, {goal}.l, {model}.objest;"]
    else:
        out += [f"display linear;                                                 // every corner of this program is a plan in whole numbers"]
    return "\n".join(out) + "\n"


def head(test, *notes):
    return [f"$title {test.name}: {test.about['title']}", "$ontext", *wrap(test.about["story"]), "", *notes, "Smaller is better. The same program as models/" + test.name + ".mps.gz. Test, rules and judge:",
            "https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark", "Written by models/gams_source.py from the tables of the test. MIT License; for the data see the page of the test.", "$offtext", "$offsymxref offsymlist offlisting", "$eolcom //", "$onlisting", ""]


def data(kind, name, says, pairs, each=8):
    """a set or a parameter with its elements, a few on a line; no line without need"""
    cells = [f"{k} {v}" if v is not None else str(k) for k, v in pairs]
    if not cells:
        return [f"{kind} {name} '{says}'; {name.split('(')[0]}({', '.join('*' if x.strip() == '*' else x.strip() for x in name[name.index('(') + 1:-1].split(','))}) = {'no' if kind == 'set' else '0'};"]
    return [f"{kind} {name} '{says}' /", *("    " + ", ".join(cells[k:k + each]) + ("," if k + each < len(cells) else "") for k in range(0, len(cells), each)), "    /;"]


def number(x):
    return write.decimal(x)


def solution(test, *puts):
    """the chosen columns, with their names in the MPS file: python grade.py from-model TEST TEST.sol"""
    return "\n".join([f"file sol / {test.name}.sol /; put sol;", *puts, "putclose sol;"]) + "\n"


def merge(test):
    T, c = test.table("train.csv"), test.numbers
    branch, follows = {}, []
    for i, r in enumerate(T, 1):
        if r["branch"] in branch:
            follows.append((f"{branch[r['branch']]}.{i}", None))
        branch[r["branch"]] = i
    out = head(test, "x(i,t): train i passes in minute t. p(i,t): it has passed by then. Trains of one branch keep their order.")
    out += [f"set i 'trains' / 1*{len(T)} /, t 'minutes' / {min(r['ready_minute'] for r in T)}*{max(r['ready_minute'] for r in T) + write.LATEST} /, k 'minutes between two trains' / 1*{c['minutes_between_trains']} /;", "alias (i,j);",
            f"scalar gap / {c['minutes_between_trains']} /, latest 'longest wait in the model' / {write.LATEST} /;"]
    out += data("parameter", "ready(i)", "minute in which it is there", ((i, r["ready_minute"]) for i, r in enumerate(T, 1)), 16) + data("parameter", "planned(i)", "minute in the timetable", ((i, r["planned_minute"]) for i, r in enumerate(T, 1)), 16)
    out += data("parameter", "riders(i)", "riders on board", ((i, number(r["riders_on_board"])) for i, r in enumerate(T, 1)), 16) + data("set", "follows(i,j)", "j is the next train of the same branch", follows, 16)
    return "\n".join(out) + """
set can(i,t) 'minutes in which it may pass', still(i,t) 'all of them but the last';
can(i,t)   = t.val >= ready(i) and t.val <= ready(i) + latest;
still(i,t) = t.val >= ready(i) and t.val <  ready(i) + latest;
binary variables x(i,t), p(i,t);
free variable lost 'minutes that riders lose';
equations goal, once(i), passed(i,t), track(t), order(i,j,t);
goal..                 lost =e= sum(can(i,t), riders(i) * (t.val - planned(i)) * x(i,t));
once(i)..              sum(can(i,t), x(i,t)) =e= 1;
passed(i,t)$still(i,t).. p(i,t) =e= p(i,t-1)$still(i,t-1) + x(i,t);
track(t)..             sum((i,k)$can(i,t+(ord(k)-1)), x(i,t+(ord(k)-1))) =l= 1;
* j has passed by minute t only if i has passed by minute t - gap
order(i,j,t)$(follows(i,j) and can(j,t))..
    p(j,t)$still(j,t) + 1$(not still(j,t)) =l= p(i,t-(gap))$still(i,t-(gap)) + 1$(t.val - gap >= ready(i) + latest);
model tunnel / all /;
""" + solve(test, "tunnel", "lost") + solution(test, "loop((i,t)$(can(i,t) and x.l(i,t) > 0.5), put 'x_' i.tl:0 '_' t.tl:0 ' 1' /);")


def yard(test):
    A, D, K, c = test.table("arrival.csv"), test.table("departure.csv"), test.table("track.csv"), test.numbers
    yards = {y: n for n, y in enumerate(sorted({r["yard"] for r in K}), 1)}
    out = head(test, "x(a,d): arrival a leaves as departure d. y(a,k): it stands on track k. o(a): it has no track. u(k): the track is used.", "b(a,i): a leaves before i, although it came first; then they cannot share a dead-end track.")
    out += [f"set a 'arrivals' / 1*{len(A)} /, d 'departures' / 1*{len(D)} /, k 'tracks' / 1*{len(K)} /;", "alias (a,i), (d,e);", f"scalar shortest 'shortest stay, minutes' / {c['shortest_stay_minutes']} /, outside 'value of a train without a track' / {c['value_of_a_train_without_a_track']} /;"]
    for s, R, what in (("a", A, "arrival"), ("d", D, "departure"), ("k", K, "track")):
        out += data("parameter", f"yard_{s}({s})", f"yard of the {what}: " + ", ".join(f"{n} {y}" for y, n in yards.items()), ((i, yards[r["yard"]]) for i, r in enumerate(R, 1)), 16)
        out += data("parameter", f"cars_{s}({s})", f"cars of the {what}", ((i, r["cars"]) for i, r in enumerate(R, 1)), 16)
        if s != "k":
            out += data("parameter", f"minute_{s}({s})", f"minute of the {what}", ((i, r["minute"]) for i, r in enumerate(R, 1)), 16)
    return "\n".join(out) + """
set can(a,d) 'may leave as', fits(a,k) 'may stand on', early(a,d) 'leaves too early', pair(a,i) 'same yard, a came first', last(d) 'last departures of a yard';
can(a,d)   = yard_a(a) = yard_d(d) and cars_a(a) = cars_d(d);
fits(a,k)  = yard_a(a) = yard_k(k) and cars_a(a) <= cars_k(k);
early(a,d) = can(a,d) and minute_d(d) + 1440 - minute_a(a) < shortest;
pair(a,i)  = yard_a(a) = yard_a(i) and minute_a(a) < minute_a(i);
last(d)    = minute_d(d) = smax(e$(yard_d(e) = yard_d(d)), minute_d(e));
binary variables x(a,d), y(a,k), o(a), u(k), b(a,i);
free variable value;
equations goal, leaves(a), taken(d), stands(a), stay(a), used(a,k), length(k), first(a,i,d), way(a,i,k);
goal..                 value =e= outside * sum(a, o(a)) + sum(k, u(k));
leaves(a)..            sum(can(a,d), x(a,d)) =e= 1;
taken(d)..             sum(can(a,d), x(a,d)) =e= 1;
stands(a)..            sum(fits(a,k), y(a,k)) + o(a) =e= 1;
stay(a)$sum(early(a,d), 1).. sum(early(a,d), x(a,d)) =l= o(a);
used(fits(a,k))..      y(a,k) =l= u(k);
length(k)..            sum(fits(a,k), cars_a(a) * y(a,k)) =l= cars_k(k) * u(k);
first(a,i,d)$(pair(a,i) and yard_d(d) = yard_a(a) and not last(d))..
    sum(e$(can(a,e) and minute_d(e) <= minute_d(d)), x(a,e)) - sum(e$(can(i,e) and minute_d(e) <= minute_d(d)), x(i,e)) =l= b(a,i);
way(a,i,k)$(pair(a,i) and fits(a,k) and fits(i,k)).. y(a,k) + y(i,k) + b(a,i) =l= 2;
model yards / all /;
""" + solve(test, "yards", "value") + solution(test, "loop(can(a,d)$(x.l(a,d) > 0.5), put 'x_' a.tl:0 '_' d.tl:0 ' 1' /);", "loop(fits(a,k)$(y.l(a,k) > 0.5), put 'y_' a.tl:0 '_' k.tl:0 ' 1' /);")


def small_vehicles(test):
    P = write.small_vehicles(test)
    out = head(test, "Every useful tour is a column: t_n_i_j_k is a van for train n that picks up riders i, j and k in this order. Choose tours that bring every rider once.")
    out += data("set", "tour", "tours", ((k, None) for k in P.columns), 12) + data("set", "rider", "train and rider", ((r[len("rider_"):], None) for r, *_ in P.rows), 16)
    out += data("parameter", "minutes(tour)", "minutes of the van", ((k, number(c)) for k, (c, _, _) in P.columns.items()), 12) + data("set", "brings(rider,tour)", "the tour brings the rider", ((f"{r[len('rider_'):]}.{k}", None) for r, _, _, terms in P.rows for k in terms), 10)
    return "\n".join(out) + """
binary variable run(tour);
free variable total 'minutes of all vans';
equations goal, once(rider);
goal..        total =e= sum(tour, minutes(tour) * run(tour));
once(rider).. sum(brings(rider,tour), run(tour)) =e= 1;
model vans / all /;
""" + solve(test, "vans", "total") + solution(test, "loop(tour$(run.l(tour) > 0.5), put tour.tl:0 ' 1' /);")


def hold(test):
    T, c = test.table("train.csv"), test.numbers
    out = head(test, "z(k,g,h): the train before is held g minutes and train k is held h minutes. One path from the first train to the last.")
    out += [f"set h 'minutes held' / 0*{c['longest_hold']} /, k 'trains' / 1*{len(T)} /;", "alias (h,g);", f"scalar apart 'fewest minutes between trains' / {c['minutes_between_trains']} /, before 'gap before the first train' / {c['first_gap']} /;"]
    out += data("parameter", "ready(k)", "minute in which it is ready", ((i, r["ready_minute"]) for i, r in enumerate(T, 1)), 16) + data("parameter", "board(k)", "riders on board", ((i, number(r["riders_on_board"])) for i, r in enumerate(T, 1)), 16)
    out += data("parameter", "further(k)", "riders a minute who wait further on", ((i, number(r["riders_a_minute_further_on"])) for i, r in enumerate(T, 1)), 16)
    return "\n".join(out) + """
parameter gap(k,g,h) 'minutes since the train before';
gap(k,g,h)$(ord(k) > 1) = ready(k) + h.val - ready(k-1) - g.val;
gap(k,'0',h)$(ord(k) = 1) = before + h.val;
set can(k,g,h);
can(k,g,h) = (ord(k) > 1 or ord(g) = 1) and gap(k,g,h) >= apart;
positive variable z(k,g,h);
z.up(k,g,h) = 1;
free variable lost 'minutes that riders lose';
equations goal, start, node(k,h);
goal..  lost =e= sum(can(k,g,h), (board(k) * h.val + further(k) * sqr(gap(k,g,h)) / 2) * z(k,g,h));
start.. sum(can('1',g,h), z('1',g,h)) =e= 1;
node(k,h)$(ord(k) < card(k)).. sum(g$can(k,g,h), z(k,g,h)) =e= sum(g$can(k+1,h,g), z(k+1,h,g));
model trains / all /;
""" + solve(test, "trains", "lost") + solution(test, "loop(can(k,g,h)$(z.l(k,g,h) > 0.5), put 'z_' k.tl:0 '_' g.tl:0 '_' h.tl:0 ' 1' /);")


def driver_match(test):
    runs, come, chain = len(test.table("run.csv")), {}, []
    for events in write.queue_of_drivers(test).values():
        last, n = None, 0
        for _, leaves, i in events:
            if leaves:
                come[i] = n
                chain += [(f"{last}.{i}", None)] if last else []
                last, n = i, 0
            else:
                n += 1
    out = head(test, "n(i): run i needs a driver who starts fresh. w(i): rested drivers who wait after run i has left. A flow at every terminal, in the order of time.")
    out += [f"set i 'runs' / 1*{runs} /;", "alias (i,j);"] + data("parameter", "come(i)", "drivers who are rested since the run before left from here", ((i, n) for i, n in sorted(come.items()) if n), 16) + data("set", "then(j,i)", "i is the next run from the same terminal", chain, 16)
    return "\n".join(out) + """
positive variables n(i), w(i);
n.up(i) = 1;
free variable fresh 'drivers who start fresh';
equations goal, run(i);
goal..   fresh =e= sum(i, n(i));
run(i).. sum(then(j,i), w(j)) + n(i) - w(i) =e= 1 - come(i);
model drivers / all /;
""" + solve(test, "drivers", "fresh") + solution(test, "loop(i$(n.l(i) > 0.5), put 'n_' i.tl:0 ' 1' /);")


def driver_days(test):
    R = test.table("run.csv")
    spots = sorted({r[k] for r in R for k in ("origin", "destination")})
    out = head(test, "n(i): a day begins with run i. x(i,j): the driver of run i takes run j next. t(i,j): minutes on duty when run j begins. z(i): the same for the last run of a day.",
               "A stronger form has whole days as columns (Desrochers and Soumis 1989): see solvers/driver_days.py.")
    out += [f"set i 'runs' / 1*{len(R)} /;", f"set s 'stations' / {', '.join(spots)} /;", "alias (i,j);", f"scalar longest 'longest day, minutes' / {test.numbers['longest_day']} /;", f"scalar rest 'shortest break, minutes' / {test.numbers['shortest_break']} /;"]
    out += data("set", "goes(i,s,s)", "run i goes from s to s", ((f"{i}.{r['origin']}.{r['destination']}", None) for i, r in enumerate(R, 1)), 10)
    out += data("parameter", "leave(i)", "minute", ((i, r["departure_min"]) for i, r in enumerate(R, 1)), 16) + data("parameter", "arrive(i)", "minute", ((i, r["arrival_min"]) for i, r in enumerate(R, 1)), 16)
    return "\n".join(out) + """
alias (s,a,b);
set from(i,s), to(i,s), link(i,j) 'one driver can take i and then j within one day';
from(i,a) = sum(goes(i,a,b), 1);
to(i,b) = sum(goes(i,a,b), 1);
link(i,j)$(leave(j) >= arrive(i) + rest and arrive(j) - leave(i) <= longest) = sum(s$(to(i,s) and from(j,s)), 1);
parameter last(i) 'latest minute on duty for run i to begin';
last(i) = longest - arrive(i) + leave(i);
binary variables n(i), x(i,j);
positive variables t(i,j), z(i);
z.up(i) = last(i);
free variable drivers;
equations goal, run(i), next(i), most(i,j), least(i,j), clock(i), finish(i);
goal..               drivers =e= sum(i, n(i));
run(i)..             n(i) + sum(link(j,i), x(j,i)) =e= 1;
next(i)..            sum(link(i,j), x(i,j)) =l= 1;
most(link(i,j))..    t(i,j) =l= last(j) * x(i,j);
least(link(i,j))..   t(i,j) =g= (leave(j) - leave(i)) * x(i,j);
clock(i)..           sum(link(i,j), t(i,j)) + z(i) =e= sum(link(j,i), t(j,i)) + sum(link(i,j), (leave(j) - leave(i)) * x(i,j));
finish(i)..          z(i) =l= last(i) * (1 - sum(link(i,j), x(i,j)));
model shifts / all /;
""" + solve(test, "shifts", "drivers") + solution(test, "loop(i$(n.l(i) > 0.5), put 'n_' i.tl:0 ' 1' /);", "loop(link(i,j)$(x.l(i,j) > 0.5), put 'x_' i.tl:0 '_' j.tl:0 ' 1' /);")


def crowded_line(test):
    c, E = test.numbers, test.table("end.csv")
    out = head(test, "y(d,t): a train leaves in direction d in minute t. q(d,t): riders who still wait after minute t. s(d,t): trains that stand there.",
               "The question of Niu and Zhou (2013): riders who come minute by minute, trains with limited places, a limited number of trains.")
    out += [f"set d 'direction' / 1*{len(E)} /, t 'minute' / 0*{c['last_minute']} /;", "alias (d,e), (t,x);", f"scalar places / {c['places']} /, run 'rider-minutes for a run' / {c['cost_of_a_run']} /, near 'fewest minutes between trains' / {c['min_gap']} /, far 'most minutes without a train' / {c['max_gap']} /;"]
    out += data("parameter", "come(d,t)", "riders who come in minute t", ((f"{r['direction']}.{r['minute']}", r["riders"]) for r in test.table("riders.csv")), 14)
    out += data("parameter", "way(d)", "minutes to the other end", ((r["direction"], r["minutes_to_other_end"]) for r in E), 8) + data("parameter", "have(d)", "trains that stand there in the morning", ((r["direction"], r["trains_standing_here_in_the_morning"]) for r in E), 8)
    return "\n".join(out) + """
parameter first(d), last(d);
first(d) = smin(t$come(d,t), t.val);
last(d) = smax(t$come(d,t), t.val);
binary variable y(d,t);
positive variables q(d,t), s(d,t);
q.fx(d,t)$(ord(t) = card(t)) = 0;
free variable value;
equations goal, queue(d,t), stand(d,t), apart(d,t), often(d,t);
goal..        value =e= sum((d,t), q(d,t) + run * y(d,t));
queue(d,t)..  q(d,t) =g= q(d,t-1) + come(d,t) - places * y(d,t);
stand(d,t)..  s(d,t) =e= s(d,t-1) + have(d)$(ord(t) = 1) + sum(e$(not sameas(e,d)), sum(x$(x.val = t.val - way(e)), y(e,x))) - y(d,t);
apart(d,t)$(t.val >= near - 1).. sum(x$(x.val > t.val - near and x.val <= t.val), y(d,x)) =l= 1;
often(d,t)$(t.val >= first(d) + far and t.val <= last(d) + 1).. sum(x$(x.val >= t.val - far and x.val < t.val), y(d,x)) =g= 1;
model line / all /;
""" + solve(test, "line", "value") + solution(test, "loop((d,t)$(y.l(d,t) > 0.5), put 'y_' d.tl:0 '_' t.tl:0 ' 1' /);")


def line_trains(test):
    ways, c = write.line_ways(test), test.numbers
    out = head(test, "z(i,s,k): train i has waited more than k minutes when it leaves into its section s; a section goes from one passing place to the next.",
               "A train is on block b at minute t if its wait is above t - came - long and not above t - came. Compare the cumulative variables of Meng and Zhou (2014).")
    last = max(first + long for way in ways for _, _, first, long in way) + c["most_wait"]
    out += [f"set i 'trains' / 1*{len(ways)} /, s 'sections of a train' / 1*{max(s for w in ways for s, *_ in w)} /, b 'blocks' / 1*{len(test.table('block.csv'))} /, k 'minutes of waiting' / 0*{c['most_wait'] - 1} /, t 'minute' / 0*{last} /;", f"scalar most / {c['most_wait']} /;"]
    out += data("set", "on(i,s,b)", "block b is in section s of train i", ((f"{i}.{s}.{b}", None) for i, w in enumerate(ways, 1) for s, b, _, _ in w), 12)
    out += data("parameter", "came(i,b)", "minute at which the train enters the block if it never waits", ((f"{i}.{b}", first) for i, w in enumerate(ways, 1) for _, b, first, _ in w), 10)
    out += data("parameter", "long(i,b)", "minutes that it takes the block, until the next train may come", ((f"{i}.{b}", long) for i, w in enumerate(ways, 1) for _, b, _, long in w), 12)
    out += data("parameter", "tracks(b)", "tracks of the block", ((r["block"], r["tracks"]) for r in test.table("block.csv")), 16)
    return "\n".join(out) + """
set go(i,s) 'the train has this section', end(i,s) 'its last section', near(b,t,i) 'the train could be there';
go(i,s) = sum(on(i,s,b), 1) > 0;
end(i,s) = go(i,s) and not go(i,s+1);
near(b,t,i) = t.val >= came(i,b) and t.val < came(i,b) + long(i,b) + most;
parameter could(b,t);
could(b,t) = sum(near(b,t,i), 1);
binary variable z(i,s,k);
free variable value;
equations goal, less(i,s,k), later(i,s,k), room(b,t);
goal..  value =e= sum((i,s,k)$end(i,s), z(i,s,k));
less(i,s,k)$(go(i,s) and ord(k) > 1)..  z(i,s,k) =l= z(i,s,k-1);
later(i,s,k)$(go(i,s) and ord(s) > 1).. z(i,s-1,k) =l= z(i,s,k);
room(b,t)$(could(b,t) > tracks(b)).. sum((i,s)$(near(b,t,i) and on(i,s,b)), 1$(t.val < came(i,b) + long(i,b)) + sum(k$(k.val = t.val - came(i,b) - long(i,b)), z(i,s,k)) - sum(k$(k.val = t.val - came(i,b)), z(i,s,k))) =l= tracks(b);
model trains / all /;
""" + solve(test, "trains", "value") + solution(test, "loop((i,s,k)$(z.l(i,s,k) > 0.5), put 'z_' i.tl:0 '_' s.tl:0 '_' k.tl:0 ' 1' /);")


def crew_days(test):
    R, days = test.table("run.csv"), write.crew_pool(test)
    row = {r["trip_id"]: i for i, r in enumerate(R, 1)}
    out = head(test, "d(k): a crew works day k. The days are a pool that a program has made: a few of the millions of legal ones.",
               "Set covering, as railways use it for crews (Caprara, Fischetti and Toth 1999). How the pool grows: see solvers/crew_days.py.")
    out += [f"set i 'trains' / 1*{len(R)} /, k 'days' / 1*{max(days)} /;"] + data("set", "on(i,k)", "train i is on day k", ((f"{row[t]}.{k}", None) for k, d in days.items() for t in d), 14)
    return "\n".join(out) + """
binary variable d(k);
free variable crews;
equations goal, train(i);
goal..      crews =e= sum(k, d(k));
train(i)..  sum(on(i,k), d(k)) =g= 1;
model days / all /;
""" + solve(test, "days", "crews") + solution(test, "loop(k$(d.l(k) > 0.5), put 'd_' k.tl:0 ' 1' /);")


def gates(test):
    S, c = test.table("stay.csv"), test.numbers
    most = c["most_shift"]
    minutes = sorted({write.gate_times(test, r, p, p)[0] for r in S for p in range(-most, most + 1)})
    out = head(test, "a(i,s), d(i,s): the landing, the departure of stay i moves by s minutes. In every minute there are at most `gates` planes.")
    out += [f"set s 'shift' / 0*{2 * most} /, i 'stays' / 1*{len(S)} /;"] + data("set", "t", "minutes in which a stay can begin", ((f"'{t}'", None) for t in minutes), 24)
    out += [f"scalar most 'longest shift' / {most} /, turn 'shortest turn' / {c['shortest_turn']} /, after 'at the gate after a landing' / {c['minutes_at_gate_after_landing']} /,", f"       before 'at the gate before a departure' / {c['minutes_at_gate_before_departure']} /, apart 'between two planes' / {c['minutes_between_planes']} /, cost 'of a gate' / {c['cost_of_a_gate']} /;"]
    out += data("parameter", "lands(i)", "minute of the landing", ((i, r["arrival_minute"]) for i, r in enumerate(S, 1) if r["arrival_minute"] is not None), 16) + data("parameter", "leaves(i)", "minute of the departure", ((i, r["departure_minute"]) for i, r in enumerate(S, 1) if r["departure_minute"] is not None), 16)
    out += data("set", "has_a(i)", "has a landing", ((i, None) for i, r in enumerate(S, 1) if r["arrival_minute"] is not None), 32) + data("set", "has_d(i)", "has a departure", ((i, None) for i, r in enumerate(S, 1) if r["departure_minute"] is not None), 32)
    return "\n".join(out) + """
parameter move(s), starts(i,s) 'the stay begins', ends(i,s) 'the gate is free again';
move(s) = ord(s) - 1 - most;
starts(i,s) = (lands(i) + move(s))$has_a(i) + (leaves(i) + move(s) - before)$(not has_a(i));
ends(i,s)   = (leaves(i) + move(s))$has_d(i) + (lands(i) + move(s) + after)$(not has_d(i)) + apart;
binary variables a(i,s), d(i,s);
integer variable gates;
gates.up = card(i);
free variable value;
equations goal, landing(i), departure(i), turns(i), minute(t);
goal..                    value =e= cost * gates + sum((i,s), abs(move(s)) * (a(i,s)$has_a(i) + d(i,s)$has_d(i)));
landing(i)$has_a(i)..     sum(s, a(i,s)) =e= 1;
departure(i)$has_d(i)..   sum(s, d(i,s)) =e= 1;
turns(i)$(has_a(i) and has_d(i)).. sum(s, move(s) * (d(i,s) - a(i,s))) =g= min(leaves(i) - lands(i), turn) - (leaves(i) - lands(i));
minute(t).. sum((i,s)$(starts(i,s) <= t.val), a(i,s)$has_a(i) + d(i,s)$(not has_a(i))) - sum((i,s)$(ends(i,s) <= t.val), d(i,s)$has_d(i) + a(i,s)$(not has_d(i))) =l= gates;
model airport / all /;
""" + solve(test, "airport", "value") + solution(test, "put 'gates ' gates.l:0:0 /;", "loop((i,s)$(has_a(i) and a.l(i,s) > 0.5), put 'a_' i.tl:0 '_' s.tl:0 ' 1' /);", "loop((i,s)$(has_d(i) and d.l(i,s) > 0.5), put 'd_' i.tl:0 '_' s.tl:0 ' 1' /);")


def blocks(test):
    c, yards = test.numbers, test.table("yard.csv")
    at = {r["yard_id"]: i for i, r in enumerate(yards, 1)}
    miles, used, of, names = {(r["from_yard"], r["to_yard"]): r["miles"] for r in test.table("miles.csv")}, {}, [], []
    out = head(test, "Every way of a group that is not too long is a column: p_k_i_j is group k in a block from yard i to yard j (rows of yard.csv).", "open(i,j): a block runs from i to j. Barnhart, Jin and Vance (2000) and Ahuja, Jha and Liu (2007) model the same question.")
    for k, (g, ways) in enumerate(write.block_paths(test), 1):
        for way, far in ways:
            stops = [at[y] for y in way]
            names.append((f"p_{k}_" + "_".join(map(str, stops)), far, stops))
            of.append((f"{names[-1][0]}.{k}", None))
            used.update({(a, b): None for a, b in zip(stops, stops[1:])})
    out += [f"set i 'yards' / 1*{len(yards)} /, k 'groups of cars' / 1*{len(test.table('group.csv'))} /;", "alias (i,j);"]
    out += data("parameter", "cars(k)", "cars in the group", ((k, g["cars"]) for k, g in enumerate(test.table("group.csv"), 1)), 16) + data("parameter", "direct(k)", "shortest miles of the group", ((k, number(miles[g["origin"], g["destination"]])) for k, g in enumerate(test.table("group.csv"), 1)), 16)
    out += data("parameter", "tracks(i)", "most blocks that the yard builds", ((at[r["yard_id"]], r["tracks"]) for r in yards), 16) + data("parameter", "most(i)", "most cars that change blocks here", ((at[r["yard_id"]], r["cars"]) for r in yards), 16) + data("parameter", "sorting(i)", "dollars for each of them", ((at[r["yard_id"]], number(r["dollars_a_car"])) for r in yards), 16)
    out += data("parameter", "least(i,j)", "fewest cars in the block", ((f"{a}.{b}", kinds.least_cars(test, miles[yards[a - 1]["yard_id"], yards[b - 1]["yard_id"]])) for a, b in sorted(used)), 12)
    out += data("set", "p", "ways", ((n, None) for n, _, _ in names), 10) + data("set", "of(p,k)", "the way belongs to the group", of, 8) + data("parameter", "miles(p)", "miles of the way", ((n, number(far)) for n, far, _ in names), 8)
    out += data("set", "ride(p,i,j)", "the way uses the block", ((f"{n}.{a}.{b}", None) for n, _, s in names for a, b in zip(s, s[1:])), 8) + data("set", "sorted(p,i)", "the cars change blocks here", ((f"{n}.{a}", None) for n, _, s in names for a in s[1:-1]), 8)
    out += [f"scalar block 'dollars a block' / {c['dollars_a_block']} /, mile 'dollars a car-mile' / {number(c['dollars_a_car_mile'])} /, behind 'dollars a car-mile left behind' / {number(c['dollars_a_car_mile_left_behind'])} /;"]
    return "\n".join(out) + """
set can(i,j) 'blocks that somebody can use', uses(k,i,j);
can(i,j)    = sum(ride(p,i,j), 1) > 0;
uses(k,i,j) = sum(of(p,k)$ride(p,i,j), 1) > 0;
binary variables go(p), open(i,j), left(k);
free variable dollars;
equations goal, once(k), runs(k,i,j), enough(i,j), places(i), work(i);
goal..  dollars =e= sum(of(p,k), cars(k) * (mile * (miles(p) - direct(k)) + sum(sorted(p,i), sorting(i))) * go(p))
                  + sum(k, behind * cars(k) * direct(k) * left(k)) + block * sum(can, open(can));
once(k)..             sum(of(p,k), go(p)) + left(k) =e= 1;
runs(uses(k,i,j))..   sum(of(p,k)$ride(p,i,j), go(p)) =l= open(i,j);
enough(can(i,j))..    sum(of(p,k)$ride(p,i,j), cars(k) * go(p)) =g= least(i,j) * open(i,j);
places(i)$sum(can(i,j), 1).. sum(can(i,j), open(i,j)) =l= tracks(i);
work(i)$sum(sorted(p,i), 1).. sum((p,k)$(of(p,k) and sorted(p,i)), cars(k) * go(p)) =l= most(i);
model railroad / all /;
""" + solve(test, "railroad", "dollars") + solution(test, "loop(p$(go.l(p) > 0.5), put p.tl:0 ' 1' /);", "loop(k$(left.l(k) > 0.5), put 'left_' k.tl:0 ' 1' /);", "loop(can(i,j)$(open.l(i,j) > 0.5), put 'b_' i.tl:0 '_' j.tl:0 ' 1' /);")


def fleet(test):
    P, trips = write.fleet(test), test.table("trip.csv")
    joins, waits = [k.split("_")[1:] for k in P.columns if k.startswith("e_")], []
    for events in write.lines_of_places(test).values():
        waits += [f"{a}.{b}" for (_, a), (_, b) in zip(events, events[1:])]
    out = head(test, "n(i): trip i starts with a new vehicle. e(i,k): after trip i its vehicle goes to the place of trip k and is there in time.", "w(i): vehicles that wait after trip i has left. A flow through places and minutes (Bunte and Kliewer 2009).")
    out += [f"set i 'trips' / 1*{len(trips)} /;", "alias (i,j,k);", f"scalar vehicle 'cost of a vehicle' / {number(test.numbers['cost_of_a_vehicle'])} /;"]
    out += data("set", "goes(i,k)", "trip i, and the first departure that its vehicle reaches at some place", ((f"{i}.{k}", None) for i, k in joins), 12)
    out += data("parameter", "empty(i,k)", "minutes of the empty run", ((f"{i}.{k}", number(P.columns[f"e_{i}_{k}"][0])) for i, k in joins if P.columns[f"e_{i}_{k}"][0]), 10) + data("set", "then(j,i)", "i is the next departure at the same place", ((w, None) for w in waits), 12)
    return "\n".join(out) + """
binary variables n(i), e(i,k);
positive variable w(i);
w.up(i) = card(i);
free variable value;
equations goal, trip(i), after(i);
goal..     value =e= vehicle * sum(i, n(i)) + sum(goes(i,k), empty(i,k) * e(i,k));
trip(i)..  n(i) + sum(goes(j,i), e(j,i)) + sum(then(j,i), w(j)) - w(i)$sum(then(i,j), 1) =e= 1;
after(i)$sum(goes(i,k), 1).. sum(goes(i,k), e(i,k)) =l= 1;
model vehicles / all /;
""" + solve(test, "vehicles", "value") + solution(test, "loop(i$(n.l(i) > 0.5), put 'n_' i.tl:0 ' 1' /);", "loop(goes(i,k)$(e.l(i,k) > 0.5), put 'e_' i.tl:0 '_' k.tl:0 ' 1' /);")


SOURCES = {f.__name__: f for f in (merge, yard, small_vehicles, hold, driver_match, gates, signal, blocks, fleet, driver_days, crew_days, crowded_line, line_trains)}


def text(test):
    return SOURCES[test.about["judge"]](test)


def wrap(s, width=130):
    line, out = "", []
    for word in s.split():
        if len(line) + len(word) > width:
            out.append(line.strip())
            line = ""
        line += " " + word
    return out + [line.strip()]


def main(names):
    for name, test in core.tests().items():
        if write.has_model(test) and (not names or name in names):
            (HERE / f"{name}.gms").write_text(text(test), encoding="utf-8")
            print(f"{name}.gms")


if __name__ == "__main__":
    main(sys.argv[1:])
