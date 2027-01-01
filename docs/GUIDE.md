# Guide

The long version of the [front page](../README.md): how to run everything, how a test is built, how to hand in a plan, a bound or a new test.

- [Everything with one click](#everything-with-one-click)
- [More than the gap](#more-than-the-gap)
- [The number of a test](#the-number-of-a-test)
- [One question, five forms](#one-question-five-forms)
- [Two sides of every answer](#two-sides-of-every-answer)
- [The same value, another plan](#the-same-value-another-plan)
- [Start here](#start-here)
- [Who is the judge?](#who-is-the-judge)
- [Change a rule, get a new test](#change-a-rule-get-a-new-test)
- [Everybody can take part](#everybody-can-take-part)
- [Hand in a result](#hand-in-a-result)
- [What is in the folders](#what-is-in-the-folders)
- [Neighbors](#neighbors)

## Everything with one click

No Git LFS and no large files: a plain download of about 1.1 MB (3 MB unpacked). The model files for solvers are not stored; a program here writes each one when it is needed, in a few seconds.

| Where | Do this |
| --- | --- |
| **in the browser** | [Open the notebook in Colab](https://colab.research.google.com/github/asu-trans-ai-lab/SchedulingNet/blob/main/replicate.ipynb), then *Run all* |
| **on GitHub** | fork, then *Actions*, *replicate*, *Run workflow*: the page with all results appears under *Summary* |
| **on your computer** | [download the zip](https://github.com/asu-trans-ai-lab/SchedulingNet/archive/refs/heads/main.zip) or clone, then `python replicate.py --install` |

It grades every stored plan and every proof again, solves every test again with five open solvers and our own programs, and writes one page. This is [how that page looks for us](../results/OPEN_PROGRAMS.md). `python replicate.py --quick` needs no package and takes about a minute.

```bash
git clone https://github.com/asu-trans-ai-lab/SchedulingNet.git
cd SchedulingNet
python grade.py simple                                       # does it work here?
python grade.py metro-05-time-station my_answer.csv          # grade a plan
python grade.py replay metro-05-time-station my_answer.csv   # what happens in it, event by event
python grade.py bound metro-05-time-station my_prices.csv    # grade a lower bound
python grade.py solver solvers/heuristic.py --seconds 20     # run a program on every test
```

## More than the gap

**The gap** here is always (best plan - best lower bound) / best plan. It needs no perfect solution: it says how far the plan can be from the best possible value at most. **The linear gap** takes the value of the linear program as the lower bound; it is never smaller than the gap. Without a lower bound there is no gap, and we say so.

A gap says how good a plan is. It does not say whether a test is a good test. We follow the example of [MIPLIB 2017](https://doi.org/10.1007/s12532-020-00194-3), which records much more than that, and give every test with a model a **passport**: [results/passport.csv](../results/passport.csv), measured by `python tools/passport.py`. It holds the kinds of variables and constraints, the range of the numbers, the blocks that come apart, the linear gap, and the search of one solver in one minute.

- **Blocks.** Take out the constraints on the shared track, and the model of [trains on one long line](../tests/freight-06-time-waynoka) falls into 32 blocks, one for each of its 32 trains. The [tunnel](../tests/metro-05-time-station) falls into 259, one for each train. This is where prices and columns begin.
- **The linear gap** is 0% for the gates, the buses and the tunnel, 19% to 27% for three railway lines with two tracks on most of their length, 5% to 68% for eight lines with mostly one track, and more than 97% for the traffic lights that we measured. For a light with eight phases the linear program alone takes more than ten minutes.
- **A first look at the MIPLIB rules** for a set that compares solvers (one solver finishes, the middle one needs more than 10 seconds), with our one-minute runs: 4 of the first 19 tests pass, 5 are too easy, 9 need a longer run, and the forecast of riders is no such model. Of the 80 tests of version 0.8 most are too easy for this purpose; the open ones are not. The easy ones stay, for students and new programs.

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

A traffic light shows how a test is built. Take [Rural Road at US 60](../tests/road-17-control-rural-us60) in Tempe: 3 phases, 7 lane groups, 231 cars.

1. **A picture you can play with**: `index.html` in its folder draws the phase-time network. A light plan is a path through it; the queues follow below. Change the greens and see what happens.
2. **Tables and rules** that people, programs and AI models read.
3. **GAMS source**, complete in one file: [`models/road-17-control-rural-us60.gms`](../models/road-17-control-rural-us60.gms). The path is Y, Newell's queue is X.
4. **An MPS file** for any other solver: [`models/road-17-control-rural-us60.mps.gz`](../models/road-17-control-rural-us60.mps.gz).

   This light is the one example that is stored. For every other test, `python models/write.py TEST` writes the MPS file and `python models/gams_source.py TEST` the GAMS source.
5. **A judge** in plain Python that counts the waiting again, and a proof that anybody can run.

## Two sides of every answer

| | The question | What you hand in | What the judge does |
| --- | --- | --- | --- |
| **The plan** (primal) | How good can it be? | a table | checks every rule, counts the value |
| **The bound** (dual) | How good can it never be? | prices, a proof by cases, or a walk through all plans | works out what they prove, in exact fractions |

You may hand in one side or both. A method that hands in both proves its own gap, so it can be tested on new days that nobody has solved. Prices can be weak but never wrong: whatever a solver, a neural network or a person says a minute of the track should cost, the judge turns it into a true lower bound. For the gates, 8 prices prove that 29,019 is the best; for the drivers, one price for each run proves that nobody can do with fewer than 116.

## The same value, another plan

Three stored plans for the [yards](../tests/metro-09-track-yard) all cost 130. If three trains in ten come up to 12 minutes late, one of them fails on 8% of the nights, the other two on 18% and 20%. The value does not show it, so there is a second look:

```bash
python grade.py late metro-09-track-yard my_answer.csv       # also for buses, drivers and gates
```

For the gates it takes the real delays of that day. It is no part of the value yet. Should it be? [Tell us](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=3-comment.yml).

## Start here

| You are | Do this |
| --- | --- |
| **a student** | Open the page of a test, look at `simple.csv`, change it by hand or in a spreadsheet, and grade it. The [gates test](../tests/airport-gates-san-francisco) and the [traffic light](../tests/road-17-control-rural-us60) also have a web page that draws the answer: download the folder and open `index.html`. |
| **working on a new algorithm** | Copy [`solvers/heuristic.py`](../solvers/heuristic.py) and change one function. Your program is called as `python my_program.py TEST_FOLDER ANSWER.csv SECONDS`; it may start a program in any language. For the tunnel, beat two rules first: [first come, first served](../solvers/first_come.py) and [the look ahead](../solvers/look_ahead.py). |
| **making or using a solver** | `python models/write.py TEST` writes a [model file](../models) (MPS). `python solvers/solve_model.py TEST --with highs` writes and solves it: the same line works for SCIP, CBC, GLPK, OR-Tools, Gurobi, CPLEX, Xpress, COPT, MOSEK and AMPL ([`solvers/adapters.py`](../solvers/adapters.py)). `python models/gams_source.py TEST` writes it as GAMS source. The free [NEOS Server](https://neos-server.org) takes both files; bring the solution back with `grade.py from-model`. `python solvers/lp_and_mip.py` shows the linear program and one minute of search for each test: [table](../results/lp_and_mip.csv). `python grade.py twin TEST` writes a model without any plan, to be proven impossible. |
| **working on proofs and bounds** | See [`solvers/van_proof.py`](../solvers/van_proof.py): cuts and cases close the vans. Nobody has a checkable proof for the [yards](../tests/metro-09-track-yard) yet: prices prove 24, the best plan is 130. The best plan for [Rural Road at Southern Avenue](../tests/road-17-control-rural-southern) is unknown. |
| **training a model** | `--days 50 --seed 1` makes new days. [`learning/tunnel_prices.py`](../learning/tunnel_prices.py) learns prices from 200 days in 2 minutes without any solved example. |
| **testing a language model or an agent** | Give it the folder of one test without `index.html`, and nothing else from here: that page and the other folders hold answers. Its `README.md` is the task. Grade the table that comes back. |
| **from another city** | `python grade.py city my_feed.zip my-city` turns any timetable in GTFS form into a test and solves it. We tried it on 34 feeds, from 8 to 11,218 trips a day; all ended with a proven best plan. For a railway: `python grade.py crews my_feed.zip my-railway` asks for the fewest crews, `python grade.py week my_feed.zip` for the fewest train sets. For another question: `python grade.py copy metro-05-time-station my-city`, then put in your tables. |
| **planning at an agency or a railroad** | [USE.md](USE.md): what a better plan changes in buses, gates, minutes and cars, how to check a plan that you have, and what these tests do not tell you. |

## Who is the judge?

A program, not a person. It checks an answer against the data and counts the value again; you can run it yourself, and it runs by itself on every pull request. We keep the [log](../results/log.csv): which value, from whom, with which program, and who has run it again. We run open programs under one simple rule, and so can you ([replicate.py](../replicate.py)); we do not run closed ones, and we do not rank solver makers. Did you run a result again? Add your name under `reproduced` in its file.

## Change a rule, get a new test

```bash
python grade.py copy metro-05-time-station slower-tunnel minutes_between_trains=3
python solvers/solve_model.py slower-tunnel --with highs
```

The copy has its own page, judge and model file at once, because all of them read the same [`test.json`](../tests/metro-05-time-station/test.json). The columns, types and units in it are described by a [JSON schema](../schemas/test.schema.json). `python grade.py json TEST` prints a whole test, tables included, as one JSON text.

## Everybody can take part

| | How | Who decides |
| --- | --- | --- |
| **Contribute** a plan, a bound, a program, a test, a paper | [paste a plan into a form](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=1-plan.yml): a program grades it in a few minutes and answers. Or a pull request | the judge, a program |
| **Evaluate** what is here | `python replicate.py`, then [say what came out](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=2-again.yml). Your name goes next to the value, also if you got another one | the numbers |
| **Comment** on a rule, a test, all of it | [one remark is enough](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=3-comment.yml) | nobody: we answer in public, and both views can stand |

[CONTRIBUTING.md](../CONTRIBUTING.md) says what takes two minutes, an hour or a week. [PEOPLE.md](PEOPLE.md) counts who did what. [PAPERS.md](PAPERS.md) lists papers, what each one asks of a good plan, and which test asks it too. Add yours.

**What we learn from the solver benchmarks.** [Hans Mittelmann's benchmarks](https://plato.asu.edu/bench.html) have shown for decades what makes such a page useful: the same files for all, open logs, a date on every table, one careful person who runs them. We try to add what scheduling needs: a real place behind every file, a plan and a floor, a judge that everybody can run, and an open door. [NEIGHBORS.md](NEIGHBORS.md) leads from each of his categories to a question here.

## Hand in a result

```bash
python grade.py save metro-13-vehicle-station my_answer.csv my-method by="Name, place" kind=heuristic method="tabu search" seconds=60 threads=1
python grade.py build
python grade.py check
```

Then open a pull request. A program grades your answer again. No value is taken on trust, and a lower bound counts as checked only if its prices or its proof show it. The steps are in [CONTRIBUTING.md](../CONTRIBUTING.md).

## What is in the folders

| | |
| --- | --- |
| [`tests`](../tests) | the tests |
| [`catalog.json`](../catalog.json) | all tests in one file: size, best value, bounds, status, papers with DOI, model, fingerprints of the tables. A map of the literature can read it and link each paper to its test |
| [`judge`](../judge) | the rules in Python, one function for each kind of question, and the check of lower bounds |
| [`models`](../models) | programs that write a test as a mathematical program, in MPS and in GAMS, and one example |
| [`replicate.py`](../replicate.py) | everything again with one command |
| [`solvers`](../solvers) | adapters for 11 solvers, and example programs to start from |
| [`learning`](../learning) | an example of a method that learns |
| [`results`](../results) | who solved what, how, in what time, who ran it again, the proofs, and a passport for every test |
| [`pictures`](../pictures) | one picture for every test and five for the whole set, drawn by [`tools/pictures.py`](../tools/pictures.py) and [`tools/overview.py`](../tools/overview.py) from the tables and the best stored plans |
| [`index.html`](../index.html) | the web page, written by `python tools/web.py`; download the folder and open it |
| [`schemas`](../schemas) | what a test and a result must contain |

## Neighbors

We stay with scheduling. [NEIGHBORS.md](NEIGHBORS.md) leads from each kind of optimization problem to a question of ours and to the collections of others, such as MIPLIB, CVRPLIB and DISPLIB.
