# All tests in one table

Pictures of them are on the [front page](README.md). How hard each one is: [LEVELS.md](LEVELS.md).

<!-- tests: written by grade.py build -->
| Number | Test | Question | Size | Example answer | Best known | Lower bound | Status |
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
- *Hard*: the three traffic lights. After a minute no solver has closed one. On Mill Avenue their plans are worse than our example answer, and on the largest light they find none. A dynamic program that carries the queues along closes the smallest light in 3 seconds. The largest one is open for everybody.
