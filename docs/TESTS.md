# All tests

One table for each kind of question. Pictures are on the [front page](../README.md); how hard each kind is: [LEVELS.md](LEVELS.md).

Smaller is better in every test. The *best known* value is what a plan really costs: an upper bound on the best possible value. The *lower bound* is a floor that no plan can go below. If the two meet, the test is solved. All runs are in [results](../results).

**Easy, middle, hard.** We gave every open solver one minute and one thread on each of the first 18 tests ([all runs](../results/OPEN_PROGRAMS.md), 31 December 2026 and 1 January 2027). It is no ranking of solvers; it shows which tests are easy, which are hard, and for whom.

![Eighteen tests, ten open programs, one minute each: who closes a test, who finds a plan, who finds none](../results/open_programs.png)

- *Easy*: gates, buses, tunnel, yards, vans, holding, drivers at one station. At least two of five solvers find the best plan and prove it. These tests are the door: for students, for new programs, for AI models. The tunnel is easier than it looks: a [rule that hears of a delay 5 minutes before](../solvers/look_ahead.py) reaches the best plan.
- *Middle*: the freight cars. Three solvers close the small test in 14 to 57 seconds; the larger one takes HiGHS 2.6 minutes. With `most_blocks=4` it takes 5.4 minutes: `python grade.py copy freight-03-blocks-ras2026-large harder most_blocks=4`.
- *Hard as it is written, easy in the right form*: [a crowded line](../tests/metro-06-time-line), 76,501 riders on a day when full trains leave people behind. Minimum cuts find the best timetable and close it in 7 seconds. [The crews of a commuter railroad](../tests/rail-23-crew-boston): 98 for 558 trains, proven in 3 seconds with whole days as columns. [Trains on one long line](../tests/freight-06-time-clovis), three real lines of 207 to 237 miles: which train waits at which passing place. The example answers cost 1.5 to 3.5 times the best ones. After a minute no solver has closed one, and the best of them are 3%, 7% and 17% above; the [proof](../solvers/train_lines.py) looks at whole train runs. [Whole days of drivers](../tests/metro-23-driver-network): with links between runs, the best of five solvers has 139 drivers after a minute and no floor above 100. With whole days as columns, as Desrochers and Soumis wrote them in 1989, [a small program](../solvers/driver_days.py) finds 116 drivers and proves it in 10 seconds. The form of the model decides, not the solver.
- *Hard*: the traffic lights. After a minute no general solver has closed one of the first three, and on the largest they find no plan. [A walk through phase and time](../solvers/light_prices.py) that carries the queues along, with prices that bring small teams of lanes to one plan, closes 14 of the 17, most of them within a minute. The other three have more cars than the crossing can take for some time; their gaps are 19%, 29% and 30%.
- *Nearly closed*: whole days of crews and drivers. In 14 of 26 networks the plan and the lower bound meet. In the others one to four people are between them. [The program](../solvers/crew_days.py) works with whole days as columns; to close the rest, the prices and the choice of days have to be found in one search.

<!-- tests: written by grade.py build -->

## Which train waits where on a shared track?

3 tests, 3 closed. Counted: minutes that all trains wait.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `41002-F06-5-01` | [freight-06-time-bluefield](../tests/freight-06-time-bluefield) | Ohio and West Virginia | 24 trains, 28 blocks, 10 passing places | 428 | 285 | 285 | solved, 1 program says so |
| `4032-F06-5-01` | [freight-06-time-clovis](../tests/freight-06-time-clovis) | Eastern New Mexico | 32 trains, 25 blocks, 11 passing places | 761 | 375 | 375 | solved, 1 program says so |
| `403-F06-5-01` | [freight-06-time-waynoka](../tests/freight-06-time-waynoka) | The Panhandle of Texas and Oklahoma | 32 trains, 24 blocks, 10 passing places | 846 | 240 | 240 | solved, 1 program says so |

## How few crews run the trains and are home again?

7 tests, 5 closed, 2 open, gap 0.7% to 1.3%. Counted: crews.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `410330-R23-4-01` | [rail-23-crew-boston](../tests/rail-23-crew-boston) | Greater Boston | 558 trains, 27 stations | 129 | 98 | 98 | solved, anybody can check it |
| `2-R23-0-01` | [rail-23-crew-brittany](../tests/rail-23-crew-brittany) | Brittany, France | 1,263 trains, 73 stations | 447 | 293 | 291 | open |
| `2-R23-0-02` | [rail-23-crew-eurostar](../tests/rail-23-crew-eurostar) | Western Europe | 89 trains, 5 stations | 45 | 38 | 38 | solved, anybody can check it |
| `2333031-R23-0-01` | [rail-23-crew-hirosaki](../tests/rail-23-crew-hirosaki) | Hirosaki, Japan | 78 trains, 4 stations | 14 | 10 | 10 | solved, anybody can check it |
| `1222200-R23-0-01` | [rail-23-crew-kumamoto](../tests/rail-23-crew-kumamoto) | Kumamoto, Japan | 151 trains, 4 stations | 25 | 15 | 15 | solved, anybody can check it |
| `9-R23-0-01` | [rail-23-crew-provence](../tests/rail-23-crew-provence) | Provence, France | 631 trains, 32 stations | 218 | 152 | 150 | open |
| `203203-R23-0-01` | [rail-23-crew-warsaw](../tests/rail-23-crew-warsaw) | Warsaw, Poland | 190 trains, 3 stations | 27 | 22 | 22 | solved, anybody can check it |

## How few train sets run the day?

3 tests, 3 closed. Counted: 1000 for a vehicle, 1 for a minute of empty driving.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2-R15-3-01` | [rail-15-vehicle-eurostar](../tests/rail-15-vehicle-eurostar) | Western Europe | 99 trips, 7 terminals | 29,000 | 29,000 | 29,000 | solved, anybody can check it |
| `9-R15-4-01` | [rail-15-vehicle-provence](../tests/rail-15-vehicle-provence) | Provence, France | 661 trips, 38 terminals | 118,000 | 116,162 | 116,162 | solved, anybody can check it |
| `203203-R15-3-01` | [rail-15-vehicle-warsaw](../tests/rail-15-vehicle-warsaw) | Warsaw, Poland | 190 trips, 3 terminals | 12,000 | 12,000 | 12,000 | solved, anybody can check it |

## Which train goes first into the tunnel?

1 test, closed: plan and lower bound meet. Counted: riders on board x minutes behind the timetable, summed.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4001013-T05-5-01` | [metro-05-time-station](../tests/metro-05-time-station) | San Francisco Bay Area | 259 trains | 142,350.6 | 139,732.2 | 139,732.2 | solved, anybody can check it |

## When does each train leave a crowded line?

1 test, closed: plan and lower bound meet. Counted: minutes that all riders wait, plus 960 for every run.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4001002-T06-4-01` | [metro-06-time-line](../tests/metro-06-time-line) | San Francisco Bay Area | 76,501 riders, 19 trains, 2 directions, 1,449 minutes | 2,107,284 | 1,239,075 | 1,239,075 | solved, 1 program says so |

## How long to hold a train, so that the gaps are even?

1 test, closed: plan and lower bound meet. Counted: minutes lost by all riders.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4001002-T17-4-01` | [metro-17-control-station](../tests/metro-17-control-station) | San Francisco Bay Area | 108 trains | 83,623.5585 | 79,431.4195 | 79,431.4195 | solved, anybody can check it |

## Which train sleeps on which track?

1 test, closed: plan and lower bound meet. Counted: tracks used + 100 for each train without a track.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `40010-T09-4-01` | [metro-09-track-yard](../tests/metro-09-track-yard) | San Francisco Bay Area | 55 trains, 66 tracks | 946 | 130 | 130 | solved, 2 programs say so |

## Which driver takes the next train?

1 test, closed: plan and lower bound meet. Counted: runs that need a new driver.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `40010-T21-4-01` | [metro-21-driver-station](../tests/metro-21-driver-station) | San Francisco Bay Area | 645 runs | 62 | 58 | 58 | solved, anybody can check it |

## How long is the queue on a platform?

1 test, waits for answers. Counted: share of the 297 numbers that are wrong, in %.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4001002-T01-0-01` | [metro-01-riders-station](../tests/metro-01-riders-station) | San Francisco Bay Area | 99 days, 1,881 hours | 58.585859 | - | 0 | waits for answers; 0 is perfect |

## How few drivers, if nobody works longer than ten hours?

1 test, closed: plan and lower bound meet. Counted: drivers.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `40010-T23-5-01` | [metro-23-driver-network](../tests/metro-23-driver-network) | San Francisco Bay Area | 645 runs | 124 | 116 | 116 | solved, anybody can check it |

## How few metro and tram drivers are home again in time?

11 tests, 5 closed, 6 open, gap 1.6% to 3.8%. Counted: drivers.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2033300-T23-0-01` | [metro-23-driver-rouen](../tests/metro-23-driver-rouen) | Rouen, France | 522 trips, 4 stations | 54 | 47 | 46 | open |
| `3000030-T23-0-01` | [metro-23-driver-tokyo](../tests/metro-23-driver-tokyo) | Tokyo, Japan | 1,892 trips, 13 stations | 308 | 256 | 252 | open |
| `21000-T23-0-01` | [tram-23-driver-angers](../tests/tram-23-driver-angers) | Angers, France | 570 trips, 7 stations | 88 | 63 | 62 | open |
| `2033012-T23-0-01` | [tram-23-driver-besancon](../tests/tram-23-driver-besancon) | Besançon, France | 454 trips, 4 stations | 47 | 42 | 42 | solved, anybody can check it |
| `2100023-T23-0-01` | [tram-23-driver-brest](../tests/tram-23-driver-brest) | Brest, France | 508 trips, 5 stations | 49 | 43 | 42 | open |
| `20333-T23-0-01` | [tram-23-driver-dijon](../tests/tram-23-driver-dijon) | Dijon, France | 660 trips, 6 stations | 76 | 63 | 62 | open |
| `1222200-T23-0-01` | [tram-23-driver-kumamoto](../tests/tram-23-driver-kumamoto) | Kumamoto, Japan | 366 trips, 8 stations | 68 | 50 | 50 | solved, anybody can check it |
| `2033310-T23-0-01` | [tram-23-driver-reims](../tests/tram-23-driver-reims) | Reims, France | 310 trips, 3 stations | 30 | 27 | 27 | solved, anybody can check it |
| `3000030-T23-0-02` | [tram-23-driver-tokyo](../tests/tram-23-driver-tokyo) | Tokyo, Japan | 388 trips, 6 stations | 89 | 71 | 71 | solved, anybody can check it |
| `20320-T23-0-01` | [tram-23-driver-torun](../tests/tram-23-driver-torun) | Toruń, Poland | 544 trips, 6 stations | 71 | 52 | 50 | open |
| `2333323-T23-0-02` | [tram-23-driver-toyama](../tests/tram-23-driver-toyama) | Toyama, Japan | 373 trips, 4 stations | 54 | 43 | 43 | solved, anybody can check it |

## How few bus drivers are home again in time?

7 tests, 3 closed, 4 open, gap 0.7% to 1.8%. Counted: drivers.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `2033303-T23-0-01` | [bus-23-driver-amiens](../tests/bus-23-driver-amiens) | Amiens, France | 1,421 trips, 47 stations | 267 | 205 | 202 | open |
| `2100331-T23-0-01` | [bus-23-driver-blackpool](../tests/bus-23-driver-blackpool) | Blackpool, England | 762 trips, 18 stations | 141 | 110 | 108 | open |
| `510-T23-0-01` | [bus-23-driver-dunedin](../tests/bus-23-driver-dunedin) | Dunedin, New Zealand | 1,346 trips, 35 stations | 183 | 144 | 144 | solved, anybody can check it |
| `203103-T23-0-01` | [bus-23-driver-joensuu](../tests/bus-23-driver-joensuu) | Joensuu, Finland | 657 trips, 45 stations | 175 | 140 | 139 | open |
| `2121130-T23-0-01` | [bus-23-driver-levis](../tests/bus-23-driver-levis) | Lévis, Canada | 629 trips, 32 stations | 169 | 117 | 117 | solved, anybody can check it |
| `2333323-T23-0-01` | [bus-23-driver-toyama](../tests/bus-23-driver-toyama) | Toyama, Japan | 773 trips, 52 stations | 197 | 136 | 136 | solved, anybody can check it |
| `2033313-T23-0-01` | [bus-23-driver-troyes](../tests/bus-23-driver-troyes) | Troyes, France | 988 trips, 45 stations | 176 | 126 | 125 | open |

## How few buses run the day?

18 tests, 18 closed. Counted: 1000 for a vehicle, 1 for a minute of empty driving.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `21000-T15-6-01` | [bus-15-vehicle-angers](../tests/bus-15-vehicle-angers) | Angers, France | 1,938 trips, 141 terminals | 356,000 | 240,735 | 240,735 | solved, anybody can check it |
| `2033011-T15-5-01` | [bus-15-vehicle-annecy](../tests/bus-15-vehicle-annecy) | Annecy, France | 1,834 trips, 45 terminals | 224,000 | 114,711 | 114,711 | solved, anybody can check it |
| `203302-T15-5-01` | [bus-15-vehicle-belfort](../tests/bus-15-vehicle-belfort) | Belfort, France | 1,368 trips, 109 terminals | 153,000 | 124,331 | 124,331 | solved, anybody can check it |
| `20330-T15-6-01` | [bus-15-vehicle-besancon](../tests/bus-15-vehicle-besancon) | Besançon, France | 2,063 trips, 157 terminals | 380,000 | 195,333 | 195,333 | solved, anybody can check it |
| `2100331-T15-5-01` | [bus-15-vehicle-blackpool](../tests/bus-15-vehicle-blackpool) | Blackpool, England | 775 trips, 19 terminals | 61,000 | 61,000 | 61,000 | solved, anybody can check it |
| `2100023-T15-5-01` | [bus-15-vehicle-brest](../tests/bus-15-vehicle-brest) | Brest, France | 1,488 trips, 73 terminals | 179,000 | 112,513 | 112,513 | solved, anybody can check it |
| `021121-T15-5-01` | [bus-15-vehicle-cannes](../tests/bus-15-vehicle-cannes) | Cannes, France | 1,705 trips, 56 terminals | 127,000 | 90,559 | 90,559 | solved, anybody can check it |
| `510-T15-5-01` | [bus-15-vehicle-dunedin](../tests/bus-15-vehicle-dunedin) | Dunedin, New Zealand | 1,463 trips, 43 terminals | 142,000 | 81,460 | 81,460 | solved, anybody can check it |
| `2-T15-5-01` | [bus-15-vehicle-east-yorkshire](../tests/bus-15-vehicle-east-yorkshire) | Hull and East Yorkshire, England | 1,975 trips, 116 terminals | 182,000 | 172,248 | 172,248 | solved, anybody can check it |
| `410-T15-4-01` | [bus-15-vehicle-greensboro](../tests/bus-15-vehicle-greensboro) | Greensboro, North Carolina | 245 trips, 11 terminals | 19,000 | 19,000 | 19,000 | solved, anybody can check it |
| `20310-T15-5-01` | [bus-15-vehicle-jyvaskyla](../tests/bus-15-vehicle-jyvaskyla) | Jyväskylä, Finland | 1,767 trips, 121 terminals | 214,000 | 131,138 | 131,138 | solved, anybody can check it |
| `1222200-T15-5-01` | [bus-15-vehicle-kumamoto](../tests/bus-15-vehicle-kumamoto) | Kumamoto, Japan | 1,073 trips, 33 terminals | 122,000 | 86,253 | 86,253 | solved, anybody can check it |
| `2121130-T15-5-01` | [bus-15-vehicle-levis](../tests/bus-15-vehicle-levis) | Lévis, Canada | 806 trips, 69 terminals | 209,000 | 81,427 | 81,427 | solved, anybody can check it |
| `2033020-T15-5-01` | [bus-15-vehicle-mulhouse](../tests/bus-15-vehicle-mulhouse) | Mulhouse, France | 1,688 trips, 95 terminals | 197,000 | 143,596 | 143,596 | solved, anybody can check it |
| `1222-T15-5-01` | [bus-15-vehicle-nagasaki](../tests/bus-15-vehicle-nagasaki) | Nagasaki, Japan | 1,608 trips, 126 terminals | 352,000 | 168,850 | 168,850 | solved, anybody can check it |
| `40-T15-6-01` | [bus-15-vehicle-phoenix](../tests/bus-15-vehicle-phoenix) | Phoenix metropolitan area, Arizona | 7,440 trips, 229 terminals | 751,000 | 591,462 | 591,462 | solved, anybody can check it |
| `203331-T15-5-01` | [bus-15-vehicle-reims](../tests/bus-15-vehicle-reims) | Reims, France | 2,024 trips, 46 terminals | 132,000 | 118,181 | 118,181 | solved, anybody can check it |
| `20320-T15-6-01` | [bus-15-vehicle-torun](../tests/bus-15-vehicle-torun) | Toruń, Poland | 2,297 trips, 71 terminals | 161,000 | 121,453 | 121,453 | solved, anybody can check it |

## How few ships run the day?

4 tests, 4 closed. Counted: 1000 for a vehicle, 1 for a minute of empty driving.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `1222133-S15-3-01` | [ferry-15-vehicle-kagoshima](../tests/ferry-15-vehicle-kagoshima) | Kagoshima, Japan | 94 trips, 2 terminals | 3,000 | 2,010 | 2,010 | solved, anybody can check it |
| `40010-S15-4-01` | [ferry-15-vehicle-san-francisco](../tests/ferry-15-vehicle-san-francisco) | San Francisco Bay Area | 208 trips, 11 terminals | 17,000 | 12,124 | 12,124 | solved, anybody can check it |
| `0211-S15-3-01` | [ferry-15-vehicle-sardinia](../tests/ferry-15-vehicle-sardinia) | Sardinia, Italy | 126 trips, 5 terminals | 5,000 | 5,000 | 5,000 | solved, anybody can check it |
| `3000002-S15-3-01` | [ferry-15-vehicle-toba](../tests/ferry-15-vehicle-toba) | Toba, Japan | 66 trips, 7 terminals | 5,000 | 4,004 | 4,004 | solved, anybody can check it |

## Which van picks up which rider?

1 test, closed: plan and lower bound meet. Counted: minutes of all vans.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4001013-T13-4-01` | [metro-13-vehicle-station](../tests/metro-13-vehicle-station) | San Francisco Bay Area | 3 trains, 108 riders | 2,323 | 1,023 | 1,023 | solved, anybody can check it |

## How few gates for one airline and one day?

17 tests, 17 closed. Counted: 1000 for a gate, 1 for a minute moved.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4101322-A09-5-01` | [airport-gates-atlanta](../tests/airport-gates-atlanta) | Atlanta airport | 1,301 flights, 798 stays at a gate | 97,000 | 87,116 | 87,116 | solved, anybody can check it |
| `4103123-A09-4-01` | [airport-gates-baltimore](../tests/airport-gates-baltimore) | Baltimore airport | 407 flights, 245 stays at a gate | 28,000 | 27,010 | 27,010 | solved, anybody can check it |
| `4103301-A09-4-01` | [airport-gates-boston](../tests/airport-gates-boston) | Boston airport | 223 flights, 161 stays at a gate | 23,000 | 19,042 | 19,042 | solved, anybody can check it |
| `4100223-A09-4-01` | [airport-gates-charlotte](../tests/airport-gates-charlotte) | Charlotte airport | 705 flights, 442 stays at a gate | 51,000 | 50,004 | 50,004 | solved, anybody can check it |
| `4100013-A09-4-01` | [airport-gates-chicago-american](../tests/airport-gates-chicago-american) | Chicago O'Hare airport | 306 flights, 201 stays at a gate | 29,000 | 28,009 | 28,009 | solved, anybody can check it |
| `4100013-A09-4-02` | [airport-gates-chicago-united](../tests/airport-gates-chicago-united) | Chicago O'Hare airport | 492 flights, 322 stays at a gate | 42,000 | 41,010 | 41,010 | solved, anybody can check it |
| `4030212-A09-5-01` | [airport-gates-dallas](../tests/airport-gates-dallas) | Dallas Fort Worth airport | 951 flights, 633 stays at a gate | 72,000 | 70,035 | 70,035 | solved, anybody can check it |
| `4032312-A09-4-01` | [airport-gates-denver](../tests/airport-gates-denver) | Denver airport | 577 flights, 357 stays at a gate | 52,000 | 52,000 | 52,000 | solved, anybody can check it |
| `4100131-A09-4-01` | [airport-gates-detroit](../tests/airport-gates-detroit) | Detroit airport | 336 flights, 216 stays at a gate | 31,000 | 30,001 | 30,001 | solved, anybody can check it |
| `4030200-A09-4-01` | [airport-gates-houston](../tests/airport-gates-houston) | Houston airport | 383 flights, 282 stays at a gate | 43,000 | 43,000 | 43,000 | solved, anybody can check it |
| `4001210-A09-4-01` | [airport-gates-las-vegas](../tests/airport-gates-las-vegas) | Las Vegas airport | 463 flights, 265 stays at a gate | 26,000 | 22,165 | 22,165 | solved, anybody can check it |
| `4033323-A09-4-01` | [airport-gates-minneapolis](../tests/airport-gates-minneapolis) | Minneapolis airport | 444 flights, 278 stays at a gate | 36,000 | 35,005 | 35,005 | solved, anybody can check it |
| `4103201-A09-4-01` | [airport-gates-new-york](../tests/airport-gates-new-york) | New York Kennedy airport | 199 flights, 156 stays at a gate | 18,000 | 16,047 | 16,047 | solved, anybody can check it |
| `4103201-A09-4-02` | [airport-gates-newark](../tests/airport-gates-newark) | Newark airport | 361 flights, 271 stays at a gate | 32,000 | 29,026 | 29,026 | solved, anybody can check it |
| `4032111-A09-4-01` | [airport-gates-phoenix](../tests/airport-gates-phoenix) | Phoenix airport | 369 flights, 223 stays at a gate | 23,000 | 20,095 | 20,095 | solved, anybody can check it |
| `4001013-A09-4-01` | [airport-gates-san-francisco](../tests/airport-gates-san-francisco) | San Francisco International Airport | 260 flights, 180 stays at a gate | 31,000 | 29,019 | 29,019 | solved, anybody can check it |
| `2221020-A09-4-01` | [airport-gates-seattle](../tests/airport-gates-seattle) | Seattle airport | 450 flights, 291 stays at a gate | 33,000 | 30,055 | 30,055 | solved, anybody can check it |

## Which light is green, and for how long?

17 tests, 14 closed, 3 open, gap 19.3% to 30.0%. Counted: seconds that all cars wait at the stop lines.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4032111-C17-5-02` | [road-17-control-apache-rural](../tests/road-17-control-apache-rural) | Tempe, Arizona | 8 phases, 436 cars in 10 minutes | 12,852 | 9,978 | 9,978 | solved, 1 program says so |
| `4032111-C17-4-03` | [road-17-control-baseline-i10](../tests/road-17-control-baseline-i10) | Tempe, Arizona | 3 phases, 866 cars in 10 minutes | 31,668 | 17,682 | 17,682 | solved, 2 programs say so |
| `4032111-C17-5-03` | [road-17-control-broadway-52nd](../tests/road-17-control-broadway-52nd) | Tempe, Arizona | 4 phases, 769 cars in 10 minutes | 26,748 | 19,322 | 19,322 | solved, 1 program says so |
| `4032111-C17-4-04` | [road-17-control-broadway-frontage](../tests/road-17-control-broadway-frontage) | Tempe, Arizona | 3 phases, 567 cars in 10 minutes | 18,494 | 12,554 | 12,554 | solved, 1 program says so |
| `4032111-C17-5-04` | [road-17-control-broadway-rural](../tests/road-17-control-broadway-rural) | Tempe, Arizona | 8 phases, 884 cars in 10 minutes | 61,806 | 48,126 | 33,706 | open |
| `4032111-C17-4-05` | [road-17-control-curry-mcclintock](../tests/road-17-control-curry-mcclintock) | Tempe, Arizona | 3 phases, 397 cars in 10 minutes | 7,926 | 4,892 | 4,892 | solved, 2 programs say so |
| `4032111-C17-4-06` | [road-17-control-elliot-price](../tests/road-17-control-elliot-price) | Tempe, Arizona | 3 phases, 529 cars in 10 minutes | 14,722 | 12,350 | 12,350 | solved, 1 program says so |
| `4032111-C17-4-07` | [road-17-control-mcclintock-us60](../tests/road-17-control-mcclintock-us60) | Tempe, Arizona | 3 phases, 608 cars in 10 minutes | 15,504 | 13,498 | 13,498 | solved, 2 programs say so |
| `4032111-C17-5-05` | [road-17-control-mill-5th](../tests/road-17-control-mill-5th) | Tempe, Arizona | 5 phases, 202 cars in 10 minutes | 4,754 | 3,480 | 3,480 | solved, 1 program says so |
| `4032111-C17-5-06` | [road-17-control-mill-university](../tests/road-17-control-mill-university) | Tempe, Arizona | 8 phases, 501 cars in 10 minutes | 19,038 | 13,078 | 13,078 | solved, 1 program says so |
| `4032111-C17-4-01` | [road-17-control-mill-us60](../tests/road-17-control-mill-us60) | Tempe, Arizona | 3 phases, 758 cars in 10 minutes | 44,802 | 33,218 | 33,218 | solved, 1 program says so |
| `4032111-C17-5-07` | [road-17-control-priest-202](../tests/road-17-control-priest-202) | Tempe, Arizona | 4 phases, 564 cars in 10 minutes | 21,706 | 12,028 | 12,028 | solved, 1 program says so |
| `4032111-C17-5-08` | [road-17-control-priest-alameda](../tests/road-17-control-priest-alameda) | Tempe, Arizona | 5 phases, 382 cars in 10 minutes | 7,498 | 4,916 | 4,916 | solved, 1 program says so |
| `4032111-C17-5-01` | [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | Tempe, Arizona | 8 phases, 1,344 cars in 15 minutes | 62,286 | 50,866 | 41,058 | open |
| `4032111-C17-5-09` | [road-17-control-rural-university](../tests/road-17-control-rural-university) | Tempe, Arizona | 8 phases, 682 cars in 10 minutes | 27,338 | 21,284 | 21,284 | solved, 1 program says so |
| `4032111-C17-4-02` | [road-17-control-rural-us60](../tests/road-17-control-rural-us60) | Tempe, Arizona | 3 phases, 231 cars in 3 minutes | 6,960 | 5,870 | 5,870 | solved, anybody can check it |
| `4032111-C17-5-10` | [road-17-control-scottsdale-202](../tests/road-17-control-scottsdale-202) | Tempe, Arizona | 6 phases, 986 cars in 10 minutes | 112,818 | 70,804 | 50,126 | open |

## Which freight cars travel together?

4 tests, 3 closed, 1 open, gap 3.1%. Counted: dollars above the car-miles that nobody can avoid: extra miles, sorting, blocks, and cars that stay behind.

| Number | Test | Place | Size | Example answer | Best known | Lower bound | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `4-F03-4-01` | [freight-03-blocks-east](../tests/freight-03-blocks-east) | The eastern United States | 85 groups, 81,417 cars, 29 yards | 47,292,702 | 4,793,715.8 | 4,793,715.8 | solved, 1 program says so |
| `9-F03-4-01` | [freight-03-blocks-ras2026](../tests/freight-03-blocks-ras2026) | United States, 23 yards | 48 groups, 64,580 cars, 23 yards | 52,852,181.6 | 7,691,879 | 7,691,879 | solved, 2 programs say so |
| `9-F03-4-02` | [freight-03-blocks-ras2026-large](../tests/freight-03-blocks-ras2026-large) | United States, 41 yards | 233 groups, 174,658 cars, 41 yards | 265,452,895.1 | 20,023,671 | 20,023,671 | solved, 2 programs say so |
| `9-F03-5-01` | [freight-03-blocks-west](../tests/freight-03-blocks-west) | The western and central United States | 499 groups, 368,290 cars, 64 yards | 683,013,966.8 | 22,351,330 | 21,667,485.318049 | open |
