# Changes

## 0.9.0 (intermediate version, for review)

Problems with a real gap between the linear program and whole trains.

- **Nine lines with trains on one track**, `freight-06-time-moffat`, `-gulf`, `-champaign`, `-havre`, `-pittsburg`, `-texas`, `-columbia`, `-crescent` and `-clovis-day`. Eight of them have a single track on 73% to 99% of their length. The linear program is 5% to 68% below the best plan. Seven are closed; Knoxville to Birmingham and the whole day from Belen to Clovis are open. The lines are real, the trains are made up.
- **They take the place of nine gate tests** (eight stay), where the linear program alone gave the best value. The set still has 99 tests.
- **[What makes a problem hard](README.md#what-makes-a-problem-hard)**, a new part of the front page with two pictures: a line with half trains and with whole trains, and how far the linear program gets on each line.
- **`solvers/train_state.py`**, an exact walk along the clock for trains on a line, and **`solvers/train_groups.py`**, prices for small groups of trains, which raise the lower bound and shorten the walk.

## 0.8.0 (intermediate version, for review)

From 19 to 99 tests.

- **Eighty new tests**, made by program from open data: the gates of 16 more airlines at their airports (one day of flight records of the United States), a day of vehicles for 16 bus networks, 4 ferries and 4 railways, among them the buses of Tokyo (15,043 trips) and the RER and Transilien trains of Paris (5,019), whole days for the crews of 6 railways and for the drivers of 18 metro, tram and bus networks, 14 more traffic lights of Tempe, and the freight cars of two more groups of railroads. They bring Japan, France, Poland, Finland, England, Italy, Canada and New Zealand into the set. The rules are those of version 0.7: there are 14 sets of rules in all.
- **Only timetables with an open license.** Each source, its number in the Mobility Database and its license are in [LICENSE-DATA.md](LICENSE-DATA.md).
- **The front page** begins with the goals, shows how a test is named by S2 squares, and one picture of all plans. The figure of the gaps now shows how high the lower bounds reach, with the linear program, general solvers and our best effort. The answer that comes with a test is called an *example answer*: it shows the form and is no method that anybody uses.
- **`solvers/light_prices.cpp`**, a stronger lower bound for traffic lights: teams of up to three lane groups are solved exactly, and prices for every step and phase bring them to one plan. For Rural Road at Southern Avenue the lower bound rises from 27,148 to 41,058; the gap falls from 46.6% to 19.3%. Fourteen of the 17 lights are closed, among them three with eight phases.
- **The long pages** are in the folder `docs` now, so the front page begins earlier.
- **`solvers/crew_days.py`** has a last step: a general solver picks the plan from all days that were ever a column.
- **`grade.py solver ... --keep`** keeps the proof and the words of the program, too. Reading large models is five times faster.


## 0.7.0 (intermediate version, for review)

Passenger railways, and how hard each problem is.

- **Five new tests**: `metro-06-time-line`, a timetable for a crowded line, 76,501 riders and trains that leave people behind (best 1,239,075, two minimum cuts say that nothing is better); `rail-23-crew-boston`, whole days for the crews of a commuter railroad (98 crews, proven by prices of the trains); `freight-06-time-clovis`, `-waynoka` and `-bluefield`, trains on three real lines of the RAS 2026 network, with made-up timetables (best 375, 240 and 285 minutes of waiting; a search over whole train runs says that nothing is better).
- **[LEVELS.md](docs/LEVELS.md)**: four levels of difficulty, and the open data sets of others in every mode with what is known about each.
- **Any railway in one line**: `grade.py crews FEED NAME` for the fewest crews, `grade.py week FEED` for the fewest train sets of a repeating week. Tried on Boston, Chicago, Philadelphia and Amtrak.
- **`solvers/train_lines.py`**: the proof for trains on one line, for everybody to repeat. We repeated two of the three.
- **`solvers/crowded_line.py`**, **`solvers/crew_days.py`**, and simple searches for all new tests in `solvers/heuristic.py`.

- **Small**: the model files are written on demand instead of stored. The repository is 3 MB instead of 20.
- **Two licenses**: CC BY 4.0 for text, tables and results, MIT for the programs.
- **The name**: SchedulingNet. Version 0.2 was called AI Transportation Scheduling Benchmark. The address of this page has the new name since 1 January 2027; GitHub forwards the old one.
- **Limits today**, on the front page.
- **A new front page with pictures**: every test drawn from its tables and its best plan, a world map, the structure behind the tests, the gaps, modes and decisions. The long text is now in [GUIDE.md](docs/GUIDE.md), the full table in [TESTS.md](docs/TESTS.md). `index.html` is a web page where the trains of one line move.
- **A passport for every test**, `results/passport.csv` and `tools/passport.py`: size, kinds of constraints, blocks, range of the numbers, linear gap, search nodes. After the example of MIPLIB 2017.

Repaired:

- `grade.py paper` refused a new paper as long as another cited one was missing. It takes it now and says what is still to do.
- A timetable feed that puts the stops after some station on the next day by mistake no longer spoils a test: trips that need more than 20 hours between two near stops are corrected, with a message.
- The terms of the Bay Area data now name all tests that use them.
- `replicate.py` and `solve_model.py` no longer pass on a lower bound that cannot be one: from a model that holds only a pool of days, or from a solver that calls a plan best while a better one is stored.

## 0.6.0 (intermediate version, for review)

What do the papers ask of a good plan, and do our tests ask it too? We went through 63 papers with this question.

- **A new test**: `metro-23-driver-network`, whole days of drivers, nobody longer than ten hours. 116 drivers, proven by prices of the runs.
- **A fifth form of proof**: `run,price`. The judge looks for the dearest day of a driver itself, in exact numbers.
- **`solvers/driver_days.py`**: whole days as columns, after Desrochers and Soumis (1989). Plan and proof in 10 seconds.
- **`solvers/look_ahead.py`**: the tunnel for somebody who does not know the delays of the whole day beforehand.
- **`grade.py late TEST answer.csv`**: how a plan of yards, buses, drivers or gates stands late trains, buses and planes.
- **Forms**: paste a plan into an issue, and a program grades it and answers. Also for results that you ran again, for comments, papers, tests and faults of the judge.
- **`grade.py again`**: your name and your value go into the file of a result that you ran again.
- **[PAPERS.md](docs/PAPERS.md)**: an open list of papers, what each asks, which test asks it too, and what is missing. `grade.py paper` adds one.
- **[PEOPLE.md](docs/PEOPLE.md)**: who did what, counted from the files.

Repaired:

- `metro-21-driver-station` was described as if its 58 were the drivers that a day needs. It has no longest day: in its best plan some drivers would work 21 hours. The pages now say what it is, a matching at terminals, and lead to the new test.
- The actual times in `flight.csv` of the gates test start again at 0 after midnight. The page of the test says so now.

## 0.5.0 (intermediate version, for review)

After a hard review of everything from the first test to the last. What it found stands here too.

- **One click**: `replicate.py` grades every stored plan and proof again, solves every test again with five open solvers and our own programs, and writes one page. A button on GitHub (`replicate`) and a notebook (`replicate.ipynb`) do the same without a computer. No Git LFS; the check refuses a file above 5 MB.
- **Results side by side**: [results/OPEN_PROGRAMS.md](results/OPEN_PROGRAMS.md), all open programs on all tests, same time, same machine.
- **Any city in one line**: `grade.py city FEED NAME` turns a timetable in GTFS form into a test and solves it. Tried on 34 feeds.
- **Two larger tests**: `bus-15-vehicle-phoenix` (7,440 bus trips) and `freight-03-blocks-ras2026-large` (233 groups of cars, 41 yards).
- **What happens in a plan**: `grade.py replay TEST answer.csv` writes every event.
- **Models without a plan**: `grade.py twin TEST`.
- **USE.md**, for people who plan at an agency or a railroad.
- `grade.py` shows how far a plan can still be from the best.
- Example searches for buses and freight blocks; before, the example program handed in the simple plan for freight.

Repaired:

- The number of a test changed when its model grew. Now it is given once and stays. `find` looks at every place of a test.
- Second categories were given too easily. Now only if the answer of the test decides that question too.
- The adapters called the value of a stopped linear program a lower bound. It is none.
- The adapter for OR-Tools fell over when the solver was stopped before it had any bound.
- The list of ways for freight groups cut some corners on tables where a detour is shorter than the direct way. The shipped test was not touched by this.

## 0.4.0 (intermediate version, for review)

- **The line under the name**: an open world model for transportation scheduling.
- **A rail test**: `freight-03-blocks-ras2026`, 48 groups of freight cars between 23 yards from the data of the INFORMS RAS 2026 competition.
- **A number for every test**: place (S2), category, size, count. A main category and second categories, a map of all categories (`map.svg`), and `python grade.py find`.
- **Adapters for 11 solvers** (`solvers/adapters.py`): HiGHS, SCIP, CBC, GLPK, OR-Tools, Gurobi, CPLEX, Xpress, COPT, MOSEK, AMPL. On three small models ten of them gave the same values; MOSEK could not be tried without a license.
- **GAMS source for every model**, not only for the lights. Each one solves the linear program first and then searches with whole numbers.
- **`solvers/lp_and_mip.py`**: linear program and one minute of search for every model, with a table.
- **A log** (`results/log.csv`) and a field `reproduced`: who ran a result again.

## 0.3.0 (intermediate version, for review)

- **Three traffic lights** of Tempe, Arizona: `road-17-control-rural-us60`, `-mill-us60`, `-rural-southern`. A light plan is a path through the phase-time network of Li, Mirchandani and Zhou (2015); the cars wait in Newell's queue.
- **GAMS source** next to the MPS files for these three.
- **A web page that draws the phase-time network**, lets you change the greens and walks through all plans in the browser.
- **A fourth form of proof**: `{"walk": "phase-time network"}` asks the judge to walk through all plans itself.
- **Programs**: the walk in Python and in C++, the rule of the longest queue, and a search for traffic lights.
- **Papers** with DOI in every test and in `catalog.json`, so that maps of the literature can link to a test and back.
- `REVIEW.md`: what we ask reviewers to check.

- `NEIGHBORS.md`: power, computing and communication as neighbors around the core, each with its open data.
- The map behind the tests has ten modes and 240 cells: robots on streets and cars on cells are new.

## 0.2.1

The seven tests are the same: the same questions, tables and numbers, and every legal answer keeps its value.

- **One JSON file for each test.** `test.json` now holds the question, the rules, the numbers, every column with its type and unit, the answer to hand in, and the sources. `rules.json` went into it. The page of a test is written from it.
- **One judge for each kind of question** (`judge/kinds.py`), not for each test. A copy of a test with other numbers or from another city needs no new code.
- **Strict reading.** A cell that is not a number is refused, with its line and column. Before, the judge of `metro-01-riders-station` counted "nan" as a right number.
- **Exact arithmetic.** Values are counted in fractions. The tiny tolerance in `metro-05-time-station` is gone.
- **Model files** for solvers (`models/`), with the way back from a solution to an answer.
- **Lower bounds that anybody can check** (`judge/bound.py`): prices of the rows, prices of the minutes, or a proof by cases.
- **New days** for methods that learn (`--days`), and an example that learns prices (`learning/`).
- **S2 cells** for every place, and a map (`places.geojson`).
- **Neighbors** (`NEIGHBORS.md`): from each kind of optimization problem to a question here and to other collections.
- **Results** (`results/`): every value and every bound is counted again on every pull request.
- Example programs: a rule of practice, a simple search, a solver on the model file, an own model, a proof by cases.
- `catalog.json`, JSON schemas, a guide for contributors.

## 0.2.0

6 metro station tests and the gates of San Francisco airport.
