# SchedulingNet: the AI Transportation Scheduling Benchmark

Scheduling questions from real timetables, streets, traffic lights, railways and airports, for solvers, new algorithms, AI models and students.

A test is one folder: the question on one page, small tables, one JSON file that describes all of it, and a simple answer to beat. The judge checks every rule, counts the value again from the data, and says which rule an answer breaks. It needs Python and nothing else.

**An open world model for transportation scheduling.** Give it a plan, and it says what happens, event by event (`grade.py replay`): where every train, queue, car and driver will be. And it says how far the plan is from the best that can be. The rules are exact and written by hand, so a learned model can be tested against them. "World model" is meant in this narrow sense: 19 tests so far, no weather, no surprises.

The name is close to [ScheduleNet](https://arxiv.org/abs/2106.03051), a learning method for scheduling with many agents. The two have nothing to do with each other.

## Everything with one click

No Git LFS and no large files: a plain download of about 1.1 MB (3 MB unpacked). The model files for solvers are not stored; a program here writes each one when it is needed, in a few seconds.

| Where | Do this |
| --- | --- |
| **in the browser** | [Open the notebook in Colab](https://colab.research.google.com/github/asu-trans-ai-lab/SchedulingNet/blob/main/replicate.ipynb), then *Run all* |
| **on GitHub** | fork, then *Actions*, *replicate*, *Run workflow*: the page with all results appears under *Summary* |
| **on your computer** | [download the zip](https://github.com/asu-trans-ai-lab/SchedulingNet/archive/refs/heads/main.zip) or clone, then `python replicate.py --install` |

It grades every stored plan and every proof again, solves every test again with five open solvers and our own programs, and writes one page. This is [how that page looks for us](results/OPEN_PROGRAMS.md). `python replicate.py --quick` needs no package and takes about a minute.

```bash
git clone https://github.com/asu-trans-ai-lab/SchedulingNet.git
cd SchedulingNet
python grade.py simple                                       # does it work here?
python grade.py metro-05-time-station my_answer.csv          # grade a plan
python grade.py replay metro-05-time-station my_answer.csv   # what happens in it, event by event
python grade.py bound metro-05-time-station my_prices.csv    # grade a lower bound
python grade.py solver solvers/heuristic.py --seconds 20     # run a program on every test
```

## The tests

<!-- tests: written by grade.py build -->
| Number | Test | Question | Size | Simple answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4001013-A09-4-01` | [airport-gates-san-francisco](tests/airport-gates-san-francisco) | How few gates for 1 airline and 1 day? | 260 flights, 180 stays at a gate | 31,000 | 29,019 | 29,019 | solved, anybody can check it |
| `40-T15-6-01` | [bus-15-vehicle-phoenix](tests/bus-15-vehicle-phoenix) | How few buses can run this day? | 7,440 trips, 229 terminals | 751,000 | 591,462 | 591,462 | solved, anybody can check it |
| `9-F03-4-01` | [freight-03-blocks-ras2026](tests/freight-03-blocks-ras2026) | Which blocks of cars does each yard build? | 48 groups, 64,580 cars, 23 yards | 52,852,181.6 | 7,691,879 | 7,691,879 | solved, 2 programs say so |
| `9-F03-4-02` | [freight-03-blocks-ras2026-large](tests/freight-03-blocks-ras2026-large) | Which blocks of cars does each yard build? | 233 groups, 174,658 cars, 41 yards | 265,452,895.1 | 20,023,671 | 20,023,671 | solved, 2 programs say so |
| `41002-F06-5-01` | [freight-06-time-bluefield](tests/freight-06-time-bluefield) | Which train waits where, so that all trains together wait least? | 24 trains, 28 blocks, 10 passing places | 428 | 285 | 285 | solved, 1 program says so |
| `4032-F06-5-01` | [freight-06-time-clovis](tests/freight-06-time-clovis) | Which train waits where, so that all trains together wait least? | 32 trains, 25 blocks, 11 passing places | 761 | 375 | 375 | solved, 1 program says so |
| `403-F06-5-01` | [freight-06-time-waynoka](tests/freight-06-time-waynoka) | Which train waits where, so that all trains together wait least? | 32 trains, 24 blocks, 10 passing places | 846 | 240 | 240 | solved, 1 program says so |
| `4001002-T01-0-01` | [metro-01-riders-station](tests/metro-01-riders-station) | How bad does the queue on a platform get, on 99 days? | 99 days, 1,881 hours | 58.585859 | - | 0 | waits for answers; 0 is perfect |
| `4001013-T05-5-01` | [metro-05-time-station](tests/metro-05-time-station) | Which train goes first into the tunnel? | 259 trains | 142,350.6 | 139,732.2 | 139,732.2 | solved, anybody can check it |
| `4001002-T06-4-01` | [metro-06-time-line](tests/metro-06-time-line) | When does each train leave a crowded line, so that riders wait least? | 76,501 riders, 19 trains, 2 directions, 1,449 minutes | 2,107,284 | 1,239,075 | 1,239,075 | solved, 1 program says so |
| `40010-T09-4-01` | [metro-09-track-yard](tests/metro-09-track-yard) | Which train sleeps on which track of 4 yards? | 55 trains, 66 tracks | 946 | 130 | 130 | solved, 2 programs say so |
| `4001013-T13-4-01` | [metro-13-vehicle-station](tests/metro-13-vehicle-station) | Which van picks up which rider? | 3 trains, 108 riders | 2,323 | 1,023 | 1,023 | solved, anybody can check it |
| `4001002-T17-4-01` | [metro-17-control-station](tests/metro-17-control-station) | How long to hold each train to even out the gaps? | 108 trains | 83,623.5585 | 79,431.4195 | 79,431.4195 | solved, anybody can check it |
| `40010-T21-4-01` | [metro-21-driver-station](tests/metro-21-driver-station) | How few drivers have to start fresh? | 645 runs | 62 | 58 | 58 | solved, anybody can check it |
| `40010-T23-5-01` | [metro-23-driver-network](tests/metro-23-driver-network) | How few drivers can run this day, if nobody works longer than ten hours? | 645 runs | 124 | 116 | 116 | solved, anybody can check it |
| `410330-R23-4-01` | [rail-23-crew-boston](tests/rail-23-crew-boston) | How few crews can run this day, if every crew is home again in time? | 558 trains, 27 stations | 129 | 98 | 98 | solved, anybody can check it |
| `4032111-C17-4-01` | [road-17-control-mill-us60](tests/road-17-control-mill-us60) | Which light is green, and for how long? | 3 phases, 758 cars in 10 minutes | 44,802 | 33,218 | 33,218 | solved, 1 program says so |
| `4032111-C17-5-01` | [road-17-control-rural-southern](tests/road-17-control-rural-southern) | Which light is green, and for how long? | 8 phases, 1,344 cars in 15 minutes | 62,286 | 50,866 | 27,148 | open |
| `4032111-C17-4-02` | [road-17-control-rural-us60](tests/road-17-control-rural-us60) | Which light is green, and for how long? | 3 phases, 231 cars in 3 minutes | 6,960 | 5,870 | 5,870 | solved, anybody can check it |
<!-- end -->

Smaller is better in every test. The *best known* value is what a plan really costs: an upper bound on the best possible value. The *lower bound* is a floor that no plan can go below. If the two meet, the test is solved. All runs are in [results](results).

**Easy, middle, hard.** We gave every open solver one minute and one thread on each test ([all runs](results/OPEN_PROGRAMS.md), 31 December 2026 and 1 January 2027). It is no ranking of solvers; it shows which tests are easy, which are hard, and for whom.

![Eighteen tests, ten open programs, one minute each: who closes a test, who finds a plan, who finds none](results/open_programs.png)

- *Easy*: gates, buses, tunnel, yards, vans, holding, drivers at one station. At least two of five solvers find the best plan and prove it. These tests are the door: for students, for new programs, for AI models. The tunnel is easier than it looks: a [rule that hears of a delay 5 minutes before](solvers/look_ahead.py) reaches the best plan.
- *Middle*: the freight cars. Three solvers close the small test in 14 to 57 seconds; the larger one takes HiGHS 2.6 minutes. With `most_blocks=4` it takes 5.4 minutes: `python grade.py copy freight-03-blocks-ras2026-large harder most_blocks=4`.
- *Hard as it is written, easy in the right form*: [a crowded line](tests/metro-06-time-line), 76,501 riders on a day when full trains leave people behind. Minimum cuts find the best timetable and close it in 7 seconds. [The crews of a commuter railroad](tests/rail-23-crew-boston): 98 for 558 trains, proven in 3 seconds with whole days as columns. [Trains on one long line](tests/freight-06-time-clovis), three real lines of 207 to 237 miles: which train waits at which passing place. The simple plans cost 1.5 to 3.5 times the best ones. After a minute no solver has closed one, and the best of them are 3%, 7% and 17% above; the [proof](solvers/train_lines.py) looks at whole train runs. [Whole days of drivers](tests/metro-23-driver-network): with links between runs, the best of five solvers has 139 drivers after a minute and no floor above 100. With whole days as columns, as Desrochers and Soumis wrote them in 1989, [a small program](solvers/driver_days.py) finds 116 drivers and proves it in 10 seconds. The form of the model decides, not the solver.
- *Hard*: the three traffic lights. After a minute no solver has closed one. On Mill Avenue their plans are worse than our simple plan, and on the largest light they find none. A dynamic program that carries the queues along closes the smallest light in 3 seconds. The largest one is open for everybody.

**[LEVELS.md](LEVELS.md)** has the four levels of difficulty, and next to our tests the open data sets of others in every mode, from Solomon's routes to train dispatching, with what is known about each.

Larger tests, a corridor and then a network, come step by step.

This is an intermediate version. Please check it with us: [REVIEW.md](REVIEW.md) says what we ask.

## Limits today

- **Small.** 19 tests. Passenger rail has one; trucks, robots and ships have none.
- **Only the United States so far**: the San Francisco Bay Area, Phoenix and Tempe, Boston, and freight lines.
- **Partly made up.** On the three rail lines the trains and their times are ours, and cars reach the traffic lights evenly. Every page says what is real.
- **Best under the written rules.** A dispatcher knows more rules than we wrote.
- **Almost no surprises.** Most tests know the whole day in advance.
- **Proofs of two kinds.** For some tests anybody can check the proof, for others one or two programs say that the plan is the best. The column *Status* says which. One traffic light is open.
- **Few hands.** One lab keeps it, and nobody outside has repeated all results yet. [You can be the first](CONTRIBUTING.md).

## More than the gap

**The gap** here is always (best plan - best lower bound) / best plan. It needs no perfect solution: it says how far the plan can be from the best possible value at most. **The linear gap** takes the value of the linear program as the lower bound; it is never smaller than the gap. Without a lower bound there is no gap, and we say so.

A gap says how good a plan is. It does not say whether a test is a good test. We follow the example of [MIPLIB 2017](https://doi.org/10.1007/s12532-020-00194-3), which records much more than that, and give every test with a model a **passport**: [results/passport.csv](results/passport.csv), measured by `python tools/passport.py`. It holds the kinds of variables and constraints, the range of the numbers, the blocks that come apart, the linear gap, and the search of one solver in one minute.

- **Blocks.** Take out the constraints on the shared track, and the model of [trains on one long line](tests/freight-06-time-waynoka) falls into 32 blocks, one for each of its 32 trains. The [tunnel](tests/metro-05-time-station) falls into 259, one for each train. This is where prices and columns begin.
- **The linear gap** is 0% for the gates, the buses and the tunnel, 19% to 27% for the three rail lines, and more than 97% for two of the three traffic lights. For the largest light the linear program alone takes more than ten minutes.
- **A first look at the MIPLIB rules** for a set that compares solvers (one solver finishes, the middle one needs more than 10 seconds), with our one-minute runs: 4 of the 19 tests pass, 5 are too easy, 9 need a longer run, and the forecast of riders is no such model. The easy ones stay, for students and new programs.

## The number of a test

`4001013-T05-5-01` is an address, like the tile numbers of a web map:

| Part | Says | Here |
| --- | --- | --- |
| `4001013` | **place**: the smallest [S2 square](https://s2geometry.io), 140 km wide or larger, that holds all of it. Two numbers that begin alike are near each other; two near places can still have different numbers, so use `find`, which looks at every place of a test. `9` is a test that crosses the edge of one of the six sides of the globe. The number is given once and never changes | San Francisco |
| `T05` | **category**: one square of the map below, mode and question. A test has a second category only if its answer decides that question too | city transit, timetable at one place |
| `5` | **size**: digits in the number of columns of its model | ten thousands |
| `01` | **count** | the first of this kind |

![Scheduling map: modes and questions, with the tests in it](map.svg)

```bash
python grade.py find 4001            # everything around San Francisco
python grade.py find F               # everything about freight rail
python grade.py find "path"          # every test with this kind of model
```

**Where they are:** [a map](places.geojson). Every place has its [S2 cell](https://s2geometry.io), so tests can be joined with other data of the same area: `python grade.py near 37.62 -122.38`.

## One question, five forms

A traffic light shows how a test is built. Take [Rural Road at US 60](tests/road-17-control-rural-us60) in Tempe: 3 phases, 7 lane groups, 231 cars.

1. **A picture you can play with**: `index.html` in its folder draws the phase-time network. A light plan is a path through it; the queues follow below. Change the greens and see what happens.
2. **Tables and rules** that people, programs and AI models read.
3. **GAMS source**, complete in one file: [`models/road-17-control-rural-us60.gms`](models/road-17-control-rural-us60.gms). The path is Y, Newell's queue is X.
4. **An MPS file** for any other solver: [`models/road-17-control-rural-us60.mps.gz`](models/road-17-control-rural-us60.mps.gz).

   This light is the one example that is stored. For every other test, `python models/write.py TEST` writes the MPS file and `python models/gams_source.py TEST` the GAMS source.
5. **A judge** in plain Python that counts the waiting again, and a proof that anybody can run.

## Two sides of every answer

| | The question | What you hand in | What the judge does |
| --- | --- | --- | --- |
| **The plan** (primal) | How good can it be? | a table | checks every rule, counts the value |
| **The bound** (dual) | How good can it never be? | prices, a proof by cases, or a walk through all plans | works out what they prove, in exact fractions |

You may hand in one side or both. A method that hands in both proves its own gap, so it can be tested on new days that nobody has solved. Prices can be weak but never wrong: whatever a solver, a neural network or a person says a minute of the track should cost, the judge turns it into a true lower bound. For the gates, 8 prices prove that 29,019 is the best; for the drivers, one price for each run proves that nobody can do with fewer than 116.

## The same value, another plan

Three stored plans for the [yards](tests/metro-09-track-yard) all cost 130. If three trains in ten come up to 12 minutes late, one of them fails on 8% of the nights, the other two on 18% and 20%. The value does not show it, so there is a second look:

```bash
python grade.py late metro-09-track-yard my_answer.csv       # also for buses, drivers and gates
```

For the gates it takes the real delays of that day. It is no part of the value yet. Should it be? [Tell us](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=3-comment.yml).

## Start here

| You are | Do this |
| --- | --- |
| **a student** | Open the page of a test, look at `simple.csv`, change it by hand or in a spreadsheet, and grade it. The [gates test](tests/airport-gates-san-francisco) and the [traffic light](tests/road-17-control-rural-us60) also have a web page that draws the answer: download the folder and open `index.html`. |
| **working on a new algorithm** | Copy [`solvers/heuristic.py`](solvers/heuristic.py) and change one function. Your program is called as `python my_program.py TEST_FOLDER ANSWER.csv SECONDS`; it may start a program in any language. For the tunnel, beat two rules first: [first come, first served](solvers/first_come.py) and [the look ahead](solvers/look_ahead.py). |
| **making or using a solver** | `python models/write.py TEST` writes a [model file](models) (MPS). `python solvers/solve_model.py TEST --with highs` writes and solves it: the same line works for SCIP, CBC, GLPK, OR-Tools, Gurobi, CPLEX, Xpress, COPT, MOSEK and AMPL ([`solvers/adapters.py`](solvers/adapters.py)). `python models/gams_source.py TEST` writes it as GAMS source. The free [NEOS Server](https://neos-server.org) takes both files; bring the solution back with `grade.py from-model`. `python solvers/lp_and_mip.py` shows the linear program and one minute of search for each test: [table](results/lp_and_mip.csv). `python grade.py twin TEST` writes a model without any plan, to be proven impossible. |
| **working on proofs and bounds** | See [`solvers/van_proof.py`](solvers/van_proof.py): cuts and cases close the vans. Nobody has a checkable proof for the [yards](tests/metro-09-track-yard) yet: prices prove 24, the best plan is 130. The best plan for [Rural Road at Southern Avenue](tests/road-17-control-rural-southern) is unknown. |
| **training a model** | `--days 50 --seed 1` makes new days. [`learning/tunnel_prices.py`](learning/tunnel_prices.py) learns prices from 200 days in 2 minutes without any solved example. |
| **testing a language model or an agent** | Give it the folder of one test without `index.html`, and nothing else from here: that page and the other folders hold answers. Its `README.md` is the task. Grade the table that comes back. |
| **from another city** | `python grade.py city my_feed.zip my-city` turns any timetable in GTFS form into a test and solves it. We tried it on 34 feeds, from 8 to 11,218 trips a day; all ended with a proven best plan. For a railway: `python grade.py crews my_feed.zip my-railway` asks for the fewest crews, `python grade.py week my_feed.zip` for the fewest train sets. For another question: `python grade.py copy metro-05-time-station my-city`, then put in your tables. |
| **planning at an agency or a railroad** | [USE.md](USE.md): what a better plan changes in buses, gates, minutes and cars, how to check a plan that you have, and what these tests do not tell you. |

## Who is the judge?

A program, not a person. It checks an answer against the data and counts the value again; you can run it yourself, and it runs by itself on every pull request. We keep the [log](results/log.csv): which value, from whom, with which program, and who has run it again. We run open programs under one simple rule, and so can you ([replicate.py](replicate.py)); we do not run closed ones, and we do not rank solver makers. Did you run a result again? Add your name under `reproduced` in its file.

## Change a rule, get a new test

```bash
python grade.py copy metro-05-time-station slower-tunnel minutes_between_trains=3
python solvers/solve_model.py slower-tunnel --with highs
```

The copy has its own page, judge and model file at once, because all of them read the same [`test.json`](tests/metro-05-time-station/test.json). The columns, types and units in it are described by a [JSON schema](schemas/test.schema.json). `python grade.py json TEST` prints a whole test, tables included, as one JSON text.

## Everybody can take part

| | How | Who decides |
| --- | --- | --- |
| **Contribute** a plan, a bound, a program, a test, a paper | [paste a plan into a form](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=1-plan.yml): a program grades it in a few minutes and answers. Or a pull request | the judge, a program |
| **Evaluate** what is here | `python replicate.py`, then [say what came out](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=2-again.yml). Your name goes next to the value, also if you got another one | the numbers |
| **Comment** on a rule, a test, all of it | [one remark is enough](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=3-comment.yml) | nobody: we answer in public, and both views can stand |

[CONTRIBUTING.md](CONTRIBUTING.md) says what takes two minutes, an hour or a week. [PEOPLE.md](PEOPLE.md) counts who did what. [PAPERS.md](PAPERS.md) lists papers, what each one asks of a good plan, and which test asks it too. Add yours.

**What we learn from the solver benchmarks.** [Hans Mittelmann's benchmarks](https://plato.asu.edu/bench.html) have shown for decades what makes such a page useful: the same files for all, open logs, a date on every table, one careful person who runs them. We try to add what scheduling needs: a real place behind every file, a plan and a floor, a judge that everybody can run, and an open door. [NEIGHBORS.md](NEIGHBORS.md) leads from each of his categories to a question here.

## Hand in a result

```bash
python grade.py save metro-13-vehicle-station my_answer.csv my-method by="Name, place" kind=heuristic method="tabu search" seconds=60 threads=1
python grade.py build
python grade.py check
```

Then open a pull request. A program grades your answer again. No value is taken on trust, and a lower bound counts as checked only if its prices or its proof show it. The steps are in [CONTRIBUTING.md](CONTRIBUTING.md).

## What is in the folders

| | |
| --- | --- |
| [`tests`](tests) | the tests |
| [`catalog.json`](catalog.json) | all tests in one file: size, best value, bounds, status, papers with DOI, model, fingerprints of the tables. A map of the literature can read it and link each paper to its test |
| [`judge`](judge) | the rules in Python, one function for each kind of question, and the check of lower bounds |
| [`models`](models) | programs that write a test as a mathematical program, in MPS and in GAMS, and one example |
| [`replicate.py`](replicate.py) | everything again with one command |
| [`solvers`](solvers) | adapters for 11 solvers, and example programs to start from |
| [`learning`](learning) | an example of a method that learns |
| [`results`](results) | who solved what, how, in what time, who ran it again, the proofs, and a passport for every test |
| [`schemas`](schemas) | what a test and a result must contain |

## Neighbors

We stay with scheduling. [NEIGHBORS.md](NEIGHBORS.md) leads from each kind of optimization problem to a question of ours and to the collections of others, such as MIPLIB, CVRPLIB and DISPLIB.

## Cite and reuse

[CITATION.cff](CITATION.cff) has the citation; GitHub shows it under "Cite this repository". Text, tables, models and results are under CC BY 4.0, programs under the [MIT License](LICENSE-CODE.txt), both with credit to the Transportation+AI Lab, Arizona State University. Tables made from OpenStreetMap are under the Open Database License. The source data keep their own terms: [LICENSE-DATA.md](LICENSE-DATA.md).

These are tests of planning methods, not advice to an agency or an airline. None of them took part in it.
