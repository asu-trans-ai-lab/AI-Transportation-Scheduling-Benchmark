# Model files for solvers

Every test that asks for a plan can be written as a mathematical program:

```bash
python models/write.py metro-21-driver-station           # the MPS file, for HiGHS, Gurobi, COPT, CPLEX, Xpress, SCIP and others
python models/gams_source.py metro-21-driver-station     # the same program as GAMS source
```

Without a name, both write all tests: about half a minute and 17 MB. So we do not store them. One example is here, the smallest traffic light (`road-17-control-rural-us60`), as MPS and as GAMS. The other programs of this repository write a model file by themselves when they need one.

The files are in free MPS format, packed with gzip. They are made from the tables of the test with plain Python, so a copy of a test with other numbers gets its own model file.

Every program is a minimization. Its smallest value is the best possible value of the test, in the same unit. Every column lies between 0 and its upper bound.

## From a solver to an answer

```bash
python solvers/solve_model.py metro-21-driver-station --with highs       # or scip, cbc, glpk, cpsat, gurobi, cplex, xpress, copt, mosek, ampl:highs
```

Or run your solver yourself, save its solution (lines with the name of a column and its value), and let us read it:

```bash
python grade.py from-model metro-21-driver-station my_solution.sol       # writes the answer and grades it
python grade.py bound metro-21-driver-station my_prices.csv              # header row,price: what these prices prove, in exact arithmetic
```

**A warning about first-order solvers.** A primal-dual method such as PDLP stops when it is close enough. The value that it prints is then not a lower bound: for the tunnel, at a tolerance of 0.01, HiGHS prints 140,101.0, which is above the best value 139,732.2. The same prices, worked out by `grade.py bound`, prove 139,653.6.

## GAMS

The GAMS source is complete, data included. It solves the linear program first, then it searches 60 seconds with whole numbers:

```bash
python models/gams_source.py freight-03-blocks-ras2026
gams models/freight-03-blocks-ras2026.gms           # writes freight-03-blocks-ras2026.sol
python grade.py from-model freight-03-blocks-ras2026 freight-03-blocks-ras2026.sol
gams models/road-17-control-rural-us60.gms          # the three lights write plan.csv
python grade.py road-17-control-rural-us60 plan.csv
```

`reslim` in the file sets the seconds, `mip=` on the command line the solver. The smallest light (1,167 rows, 1,821 columns) and the drivers fit into a GAMS system with a demo license; the others need a full one. We compared the other sources with the MPS files on smaller copies: linear program and best value are the same. `python models/gams_source.py TEST` writes the source for your own copy of a test. The MPS file and the GAMS source are the same program. For the lights the names differ: `go_p`, `y_p_t`, `x_p_r_t`, `w_g_t` are `go`, `stay`, `move`, `queue`.

## Models without a plan

A solver should also find out that nothing is possible. `python grade.py twin TEST` writes `TEST-no-plan.mps.gz`: the same model with one more row that asks for a value below the best possible one.

## What the names of the columns say

| Test | Columns | Kind of program |
| --- | --- | --- |
| airport-gates-san-francisco | `gates`: number of gates. `a_i_s`, `d_i_s`: the landing, the departure of row i of `stay.csv` moves by s - `most_shift` minutes. | whole numbers |
| bus-15-vehicle-phoenix, and all tests made by `grade.py city` | `n_i`: trip i starts with a new vehicle. `e_i_k`: after trip i the vehicle goes to the place of trip k and is there in time. `w_i`: vehicles that wait at a place after trip i has left. | whole numbers: a flow through places and minutes |
| freight-03-blocks-ras2026 and -large | `p_k_i_j_...`: group k travels in a block from yard i to yard j and so on; all ways that are not too long are listed (3,960 and 6,026). `left_k`: it stays behind. `b_i_j`: a block runs from i to j. | whole numbers: network design with a way for each column |
| metro-05-time-station | `x_i_t`: the train in row i passes in minute t. `p_i_t`: it has passed by then. | whole numbers |
| freight-06-time-clovis, -waynoka, -bluefield | `z_i_s_k`: the train in row i has waited more than k minutes when it leaves into its section s, from one passing place to the next. So each train is a staircase, and a limit on a block needs two columns for each train. | whole numbers |
| metro-06-time-line | `y_d_t`: a train of direction d leaves in minute t. `q_d_t`: riders who wait after that minute. `s_d_t`: trains that stand at that end. | whole numbers |
| metro-09-track-yard | `x_i_j`: arrival i leaves as departure j. `y_i_k`: it stands on track k. `o_i`: it has no track. `u_k`: track k is used. `b_i_j`: i leaves before j. | whole numbers |
| metro-13-vehicle-station | `t_n_i_j_k`: a van for train n picks up riders i, j, k in this order. All 4,546 useful tours are listed. | whole numbers, each rider once |
| metro-17-control-station | `z_k_g_h`: the train before is held g minutes, train k is held h minutes. | linear: a shortest path |
| rail-23-crew-boston, and all tests made by `grade.py crews` | `d_k`: day k of `rail-23-crew-boston.days.csv.gz` is worked. That file holds a pool of 3,870 good days out of 2,776,047 legal ones, so the best value of this file is a plan and no lower bound; the lower bound comes from the prices of the trains and a walk through all days. | whole numbers: every train covered |
| road-17-control-... (3 lights) | `go_p`: the plan starts with phase p. `y_p_t`: phase p stays green in step t. `x_p_r_t`: at step t phase p ends; then come the clearance and the shortest green of phase r. `w_g_t`: cars of lane group g that wait after step t. | whole numbers: one path (Y) that opens the gates of a fluid queue (X) |
| metro-21-driver-station | `n_i`: run i needs a new driver. `w_i`: rested drivers who wait after run i has left. | linear: a flow on a network |

`metro-01-riders-station` asks for numbers and not for a plan, so it has no model.

**One limit to know.** In `metro-05-time-station` a train passes at most 90 minutes after it is ready. In the best plan no train with riders waits longer than 10 minutes, and a dynamic program without this limit gives the same value, 139,732.2.

Sizes are in `catalog.json`; times and bounds are in [results](../results).
