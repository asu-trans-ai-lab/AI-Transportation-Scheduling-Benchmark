$title road-17-control-rural-us60: A traffic light as a path through phases and time
$ontext
Rural Road crosses the ramps of the US 60 freeway in Tempe. Three groups of cars want green: those from the ramp, those on Rural
Road in both directions, and those northbound who turn left onto the freeway. In three minutes 231 cars come. Which phase is green
when, so that all cars together wait as little as possible?

The light walks through the phase-time network of Li, Mirchandani and Zhou (2015): a node is a phase and a time, an arc keeps the phase
or changes it. A change takes the clearance and the shortest green of the next phase at once, so every path is a legal plan.
All times are in steps of 2 seconds. Smaller is better. Test, rules and judge:
https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark
Written by models/gams_source.py from the tables of the test. MIT License.
$offtext
$offsymxref offsymlist offlisting
$eolcom //
$onlisting

sets
    p 'phases' /
      1 'US 60 ramp'
      2 'Rural Road, both directions'
      3 'Rural Road northbound, with the left turn to the freeway'
    /
    t 'steps' / 1*120 /
    g 'lane groups' /
      g1 'Rural Road north left'
      g2 'Rural Road north through'
      g3 'Rural Road south through'
      g4 'Rural Road south right'
      g5 'US 60 WB west left'
      g6 'US 60 WB west through'
      g7 'US 60 WB west right'
    /;

scalar step 'seconds in a step' / 2 /;

parameter lanes(g) 'cars that can go in a step of green' / g1 2, g2 3, g3 3, g4 1, g5 1, g6 1, g7 1 /;
parameter short0(p) 'shortest green at the start, steps' / 1 20, 2 9, 3 5 /;

table clear(*,*) 'clearance from the phase of the row to the phase of the column, steps'
              1    2    3
    1         0    3    3
    2         3    0    3
    3         3    3    0
;

table short(*,*) 'shortest green of the phase of the column after the phase of the row, steps'
              1    2    3
    1         0    9    5
    2        20    0    5
    3        20    9    0
;

table green(*,*) '1: the lane group has green in this phase'
              1    2    3
    g1        0    0    1
    g2        0    1    1
    g3        0    1    0
    g4        0    1    0
    g5        1    0    0
    g6        1    0    0
    g7        1    0    0
;

parameter come(g,t) 'cars that come in a step' /
      g1.2 1, g1.6 1, g1.9 1, g1.12 1, g1.16 1, g1.19 1, g1.22 1, g1.26 1, g1.29 1, g1.32 1
      g1.36 1, g1.39 1, g1.42 1, g1.46 1, g1.49 1, g1.52 1, g1.56 1, g1.59 1, g1.62 1, g1.66 1
      g1.69 1, g1.72 1, g1.76 1, g1.79 1, g1.82 1, g1.86 1, g1.89 1
      g2.1 1, g2.2 1, g2.3 1, g2.4 1, g2.5 1, g2.6 1, g2.7 1, g2.8 1, g2.9 1, g2.10 1
      g2.11 1, g2.12 1, g2.13 1, g2.14 1, g2.15 1, g2.16 1, g2.17 1, g2.18 1, g2.19 1, g2.20 1
      g2.21 1, g2.22 1, g2.23 1, g2.24 1, g2.25 1, g2.26 1, g2.27 1, g2.28 1, g2.29 1, g2.30 1
      g2.31 1, g2.32 1, g2.33 1, g2.34 1, g2.35 1, g2.36 1, g2.37 1, g2.38 1, g2.39 1, g2.40 1
      g2.41 1, g2.42 1, g2.43 1, g2.44 1, g2.45 1, g2.46 1, g2.47 1, g2.48 1, g2.49 1, g2.50 1
      g2.51 1, g2.52 1, g2.53 1, g2.54 1, g2.55 1, g2.56 1, g2.57 1, g2.58 1, g2.59 1, g2.60 1
      g2.61 1, g2.62 1, g2.63 1, g2.64 1, g2.65 1, g2.66 1, g2.67 1, g2.68 1, g2.69 1, g2.70 1
      g2.71 1, g2.72 1, g2.73 1, g2.74 1, g2.75 1, g2.76 1, g2.77 1, g2.78 1, g2.79 1, g2.80 1
      g2.81 1, g2.82 1, g2.83 1, g2.84 1, g2.85 1, g2.86 1, g2.87 1, g2.88 1, g2.89 1, g2.90 1
      g3.2 1, g3.4 1, g3.6 1, g3.8 1, g3.11 1, g3.13 1, g3.15 1, g3.17 1, g3.20 1, g3.22 1
      g3.24 1, g3.26 1, g3.29 1, g3.31 1, g3.33 1, g3.35 1, g3.38 1, g3.40 1, g3.42 1, g3.44 1
      g3.47 1, g3.49 1, g3.51 1, g3.53 1, g3.56 1, g3.58 1, g3.60 1, g3.62 1, g3.65 1, g3.67 1
      g3.69 1, g3.71 1, g3.74 1, g3.76 1, g3.78 1, g3.80 1, g3.83 1, g3.85 1, g3.87 1, g3.89 1
      g4.5 1, g4.13 1, g4.21 1, g4.29 1, g4.37 1, g4.46 1, g4.54 1, g4.62 1, g4.70 1, g4.78 1
      g4.86 1
      g5.3 1, g5.8 1, g5.14 1, g5.19 1, g5.24 1, g5.30 1, g5.35 1, g5.40 1, g5.46 1, g5.51 1
      g5.56 1, g5.61 1, g5.67 1, g5.72 1, g5.77 1, g5.83 1, g5.88 1
      g6.23 1, g6.68 1
      g7.2 1, g7.4 1, g7.6 1, g7.8 1, g7.10 1, g7.12 1, g7.14 1, g7.16 1, g7.18 1, g7.20 1
      g7.22 1, g7.24 1, g7.26 1, g7.28 1, g7.30 1, g7.32 1, g7.34 1, g7.36 1, g7.38 1, g7.40 1
      g7.42 1, g7.44 1, g7.47 1, g7.49 1, g7.51 1, g7.53 1, g7.55 1, g7.57 1, g7.59 1, g7.61 1
      g7.63 1, g7.65 1, g7.67 1, g7.69 1, g7.71 1, g7.73 1, g7.75 1, g7.77 1, g7.79 1, g7.81 1
      g7.83 1, g7.85 1, g7.87 1, g7.89 1
    /;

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
option optcr = 0, reslim = 60;
light.limrow = 0; light.limcol = 0; light.solprint = 2;
scalar linear 'value of the linear program: no plan is below it';
solve light using rmip minimizing waiting;
linear = waiting.l;
solve light using mip minimizing waiting;
display linear, waiting.l, light.objest;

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
