# AI Transportation Scheduling Benchmark

Scheduling tests from real transportation data, for AI models, solvers and students.

Each test is 1 folder. It holds the question on 1 page, small tables, a simple answer, and a judge. The judge needs only Python. It names the rule that an answer breaks, or it counts the value again from the data.

## Tests

**Metro: 1 real system, seen at a station.** The 6 tests go through the work of a metro day: riders, timetable, tracks, vehicles, control, drivers.

| Test | What | Question | Size | Simple answer | What the value counts |
| --- | --- | --- | --- | --- | --- |
| [metro-01-riders-station](tests/metro-01-riders-station) | riders | How bad does the queue on a platform get, on 99 days? | 99 days, 1,881 hours | 58.59 | share of the 297 numbers that are wrong, in % |
| [metro-05-time-station](tests/metro-05-time-station) | timetable | Which train goes first into the tunnel? | 259 trains | 142,350.6 | riders on board x minutes behind the timetable, summed |
| [metro-09-track-yard](tests/metro-09-track-yard) | tracks | Which train sleeps on which track of 4 yards? | 55 trains, 66 tracks | 946 | tracks used + 100 for each train without a track |
| [metro-13-vehicle-station](tests/metro-13-vehicle-station) | vehicles | Which van picks up which rider? | 3 trains, 108 riders | 2,323 | minutes of all vans |
| [metro-17-control-station](tests/metro-17-control-station) | control | How long to hold each train to even out the gaps? | 108 trains | 83,623.5585 | minutes lost by all riders |
| [metro-21-driver-station](tests/metro-21-driver-station) | drivers | How few drivers have to start fresh? | 645 runs | 62 | runs that need a new driver |

**Air: 1 airline at 1 airport.**

| Test | What | Question | Size | Simple answer | What the value counts |
| --- | --- | --- | --- | --- | --- |
| [airport-gates-san-francisco](tests/airport-gates-san-francisco) | tracks | How few gates for 1 airline and 1 day? | 260 flights, 180 stays at a gate | 31,000 | 1000 for a gate, 1 for a minute moved |

Smaller is better in every test. `metro-01` asks for right numbers and not for a plan: its value is the share of wrong ones. The page of each test says what is real, what is chosen and what is made up.

This is version 0.2, with 7 tests. The benchmark grows in small steps: the station first, then the line, then the whole network. The number of a metro test is its place in the whole plan, so there are gaps for now.

## Use it

```bash
git clone https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark.git
cd AI-Transportation-Scheduling-Benchmark
python grade.py list
python grade.py simple                                          # does it work here?
python grade.py airport-gates-san-francisco my_answer.csv       # grade 1 answer
python grade.py solver my_solver.py --seconds 300               # run a program on every test
python grade.py solver my_solver.py metro-09-track-yard         # or on 1 test
```

It needs Python 3.9 or later and no packages.

**An AI model.** Give it the files of 1 test folder, without `grade.py` and `index.html`. The `README.md` there is the task. Save the table that comes back as a CSV file and grade it.

**A program.** It is called as `python my_solver.py TEST_FOLDER ANSWER.csv SECONDS`, reads the tables and writes the answer. Start from `example_solver.py`.

**By hand.** Download the folder of the gates test and open its `index.html` in a browser. It draws the answer gate by gate and grades it.

## When you report a result

Say which model or program made it, on what date, with how many seconds, and on which try. Say if it had seen the answer of the simple method (`simple.csv`), which is in the folder.

## License

CC BY 4.0, https://creativecommons.org/licenses/by/4.0/, with credit to the Transportation+AI Lab, Arizona State University. 2 tables are made from OpenStreetMap and are under the Open Database License. The source data keep their own terms. All of this is in [LICENSE-DATA.md](LICENSE-DATA.md).
