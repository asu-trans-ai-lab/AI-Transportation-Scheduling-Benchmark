# Results

This page is written from the files in this folder. Every value here was counted again by the judge, and every checked bound was counted again from its prices.

**How to read it.** The *value* of a plan is an upper bound on the best possible value. A *lower bound* is a floor that no plan can go below. If the two meet, the test is solved. *Lower bound, checked* is proven by a file in `results/proofs` with exact arithmetic, so nobody has to trust a solver. *Lower bound, reported* is the word of a solver. *Above the best*: 100% is the best value known for the test.

All open programs side by side, with the same minute and the same machine: [OPEN_PROGRAMS.md](OPEN_PROGRAMS.md).

## Where each test stands

| Test | Simple answer | Best value | By | Lower bound, checked | Lower bound, reported | Status |
| --- | --- | --- | --- | --- | --- | --- |
| [airport-gates-san-francisco](../tests/airport-gates-san-francisco) | 31,000 | 29,019 | highs | 29,019 | 29,019 | solved, anybody can check it |
| [bus-15-vehicle-phoenix](../tests/bus-15-vehicle-phoenix) | 751,000 | 591,462 | highs, scip | 591,462 | 591,462 | solved, anybody can check it |
| [freight-03-blocks-ras2026](../tests/freight-03-blocks-ras2026) | 52,852,181.6 | 7,691,879 | highs, scip | 4,713,019.8 | 7,691,879 | solved, 2 programs say so |
| [freight-03-blocks-ras2026-large](../tests/freight-03-blocks-ras2026-large) | 265,452,895.1 | 20,023,671 | highs, scip | 17,782,686.4 | 20,023,671 | solved, 2 programs say so |
| [freight-06-time-bluefield](../tests/freight-06-time-bluefield) | 428 | 285 | train_tree.py | - | 285 | solved, 1 program says so |
| [freight-06-time-clovis](../tests/freight-06-time-clovis) | 761 | 375 | train_tree.py | - | 375 | solved, 1 program says so |
| [freight-06-time-waynoka](../tests/freight-06-time-waynoka) | 846 | 240 | train_tree.py | - | 240 | solved, 1 program says so |
| [metro-01-riders-station](../tests/metro-01-riders-station) | 58.585859 | - |  | 0 | - | waits for answers; 0 is perfect |
| [metro-05-time-station](../tests/metro-05-time-station) | 142,350.6 | 139,732.2 | heuristic.py, highs, look_ahead.py, tunnel_prices.py | 139,732.2 | 139,732.2 | solved, anybody can check it |
| [metro-06-time-line](../tests/metro-06-time-line) | 2,107,284 | 1,239,075 | crowded_line.py | - | 1,239,075 | solved, 1 program says so |
| [metro-09-track-yard](../tests/metro-09-track-yard) | 946 | 130 | cp-sat, heuristic.py, highs | 24 | 130 | solved, 2 programs say so |
| [metro-13-vehicle-station](../tests/metro-13-vehicle-station) | 2,323 | 1,023 | heuristic.py, highs, van_proof.py | 1,023 | 1,023 | solved, anybody can check it |
| [metro-17-control-station](../tests/metro-17-control-station) | 83,623.5585 | 79,431.4195 | highs | 79,431.4195 | 79,431.4195 | solved, anybody can check it |
| [metro-21-driver-station](../tests/metro-21-driver-station) | 62 | 58 | heuristic.py, highs | 58 | 58 | solved, anybody can check it |
| [metro-23-driver-network](../tests/metro-23-driver-network) | 124 | 116 | driver_days.py | 116 | 116 | solved, anybody can check it |
| [rail-23-crew-boston](../tests/rail-23-crew-boston) | 129 | 98 | crew_days.py | 98 | 98 | solved, anybody can check it |
| [road-17-control-mill-us60](../tests/road-17-control-mill-us60) | 44,802 | 33,218 | phase_time_walk.cpp | 881.275555 | 33,218 | solved, 1 program says so |
| [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | 62,286 | 50,866 | phase_time_walk.cpp | - | 27,148 | open |
| [road-17-control-rural-us60](../tests/road-17-control-rural-us60) | 6,960 | 5,870 | phase_time_walk.py | 5,870 | 5,870 | solved, anybody can check it |

## airport-gates-san-francisco

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-san-francisco--highs.json) | solver | 29,019 | 0.00% | 29,019 | 0.1 | 1 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](airport-gates-san-francisco--example-heuristic.json) | heuristic | 29,025 | 0.02% | - | 36 | 1 | time limit | 2026-12-30 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-phoenix

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-phoenix--highs.json) | solver | 591,462 | 0.00% | 591,462 | 5.9 | 1 | optimal | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [scip 10.01](bus-15-vehicle-phoenix--scip.json) | solver | 591,462 | 0.00% | - | 35.9 | 1 | optimal | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## freight-03-blocks-ras2026

Dollars above the car-miles that nobody can avoid: extra miles, sorting, blocks, and cars that stay behind.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](freight-03-blocks-ras2026--highs.json) | solver | 7,691,879 | 0.00% | 4,713,019.8 | 14.2 | 1 | optimal | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [scip 10.01](freight-03-blocks-ras2026--scip.json) | solver | 7,691,879 | 0.00% | - | 20.9 | 1 | optimal | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## freight-03-blocks-ras2026-large

Dollars above the car-miles that nobody can avoid: extra miles, sorting, blocks, and cars that stay behind.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](freight-03-blocks-ras2026-large--highs.json) | solver | 20,023,671 | 0.00% | 17,782,686.4 | 153.5 | 1 | optimal | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [scip 10.01](freight-03-blocks-ras2026-large--scip.json) | solver | 20,023,671 | 0.00% | - | 181.5 | 1 | optimal | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## freight-06-time-bluefield

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_tree.py 1](freight-06-time-bluefield--train-runs.json) | exact method | 285 | 0.00% | - | 660 | 4 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](freight-06-time-bluefield--example-heuristic.json) | heuristic | 428 | 50.18% | - | 60 | 1 | time limit | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-clovis

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_tree.py 1](freight-06-time-clovis--train-runs.json) | exact method | 375 | 0.00% | - | 4200 | 4 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](freight-06-time-clovis--example-heuristic.json) | heuristic | 519 | 38.40% | - | 60 | 1 | time limit | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-waynoka

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_tree.py 1](freight-06-time-waynoka--train-runs.json) | exact method | 240 | 0.00% | - | 720 | 4 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](freight-06-time-waynoka--example-heuristic.json) | heuristic | 301 | 25.42% | - | 60 | 1 | time limit | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## metro-05-time-station

Riders on board x minutes behind the timetable, summed.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [look_ahead.py 1](metro-05-time-station--look-ahead.json) | heuristic | 139,732.2 | 0.00% | - | 0.2 | 1 | end of the day | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [tunnel_prices.py 1](metro-05-time-station--learned-prices.json) | learned method | 139,732.2 | 0.00% | 139,671.5 | 1 | 1 | one pass | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [highs 1.16.1](metro-05-time-station--highs.json) | solver | 139,732.2 | 0.00% | 139,732.2 | 4.1 | 1 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](metro-05-time-station--example-heuristic.json) | heuristic | 139,732.2 | 0.00% | - | 36 | 1 | time limit | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [first_come.py 1](metro-05-time-station--first-come.json) | heuristic | 140,266.8 | 0.38% | - | 1 | 1 | rule done | 2026-12-30 | Transportation+AI Lab, Arizona State University |

## metro-06-time-line

Minutes that all riders wait, plus 960 for every run.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crowded_line.py 1](metro-06-time-line--minimum-cuts.json) | exact method | 1,239,075 | 0.00% | - | 6.6 | 1 | no plan is better, by two minimum cuts | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](metro-06-time-line--example-heuristic.json) | heuristic | 1,250,754 | 0.94% | - | 54 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## metro-09-track-yard

Tracks used + 100 for each train without a track.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [cp-sat 9.15.6755](metro-09-track-yard--cp-sat.json) | solver | 130 | 0.00% | - | 2 | 4 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](metro-09-track-yard--example-heuristic.json) | heuristic | 130 | 0.00% | - | 36 | 1 | time limit | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [highs 1.16.1](metro-09-track-yard--highs.json) | solver | 130 | 0.00% | 24 | 45.1 | 1 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |

## metro-13-vehicle-station

Minutes of all vans.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](metro-13-vehicle-station--highs.json) | solver | 1,023 | 0.00% | 992 | 3.9 | 1 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [van_proof.py 1](metro-13-vehicle-station--cuts-and-cases.json) | exact method | 1,023 | 0.00% | 1,023 | 7 | 1 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](metro-13-vehicle-station--example-heuristic.json) | heuristic | 1,023 | 0.00% | - | 36 | 1 | time limit | 2026-12-30 | Transportation+AI Lab, Arizona State University |

## metro-17-control-station

Minutes lost by all riders.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](metro-17-control-station--highs.json) | solver | 79,431.4195 | 0.00% | 79,431.4195 | 0.1 | 1 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](metro-17-control-station--example-heuristic.json) | heuristic | 79,439.4275 | 0.01% | - | 1 | 1 | nothing gets better | 2026-12-30 | Transportation+AI Lab, Arizona State University |

## metro-21-driver-station

Runs that need a new driver.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](metro-21-driver-station--highs.json) | solver | 58 | 0.00% | 58 | 0.2 | 1 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](metro-21-driver-station--example-heuristic.json) | heuristic | 58 | 0.00% | - | 1 | 1 | nothing gets better | 2026-12-30 | Transportation+AI Lab, Arizona State University |

## metro-23-driver-network

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [driver_days.py 1](metro-23-driver-network--whole-days.json) | exact method | 116 | 0.00% | 116 | 9.9 | 1 | plan and lower bound meet | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](metro-23-driver-network--example-heuristic.json) | heuristic | 119 | 2.59% | - | 54 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [cbc devel](metro-23-driver-network--cbc.json) | solver | 139 | 19.83% | - | 61 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## rail-23-crew-boston

Crews.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 1](rail-23-crew-boston--whole-days.json) | exact method | 98 | 0.00% | 98 | 3 | 1 | plan and lower bound meet | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](rail-23-crew-boston--example-heuristic.json) | heuristic | 124 | 26.53% | - | 54 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## road-17-control-mill-us60

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.cpp 1](road-17-control-mill-us60--phase-time-walk.json) | exact method | 33,218 | 0.00% | - | 63 | 2 | every plan covered | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](road-17-control-mill-us60--example-heuristic.json) | heuristic | 33,594 | 1.13% | - | 60 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [highs 1.16.1](road-17-control-mill-us60--highs.json) | solver | 37,270 | 12.20% | 881.275555 | 300.2 | 2 | time limit reached | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## road-17-control-rural-southern

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.cpp 1](road-17-control-rural-southern--phase-time-walk.json) | heuristic | 50,866 | 0.00% | - | 502 | 2 | walk finished, not every plan covered | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](road-17-control-rural-southern--example-heuristic.json) | heuristic | 58,112 | 14.25% | - | 60 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## road-17-control-rural-us60

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.py 1](road-17-control-rural-us60--phase-time-walk.json) | exact method | 5,870 | 0.00% | 5,870 | 1.3 | 1 | every plan covered | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](road-17-control-rural-us60--example-heuristic.json) | heuristic | 5,910 | 0.68% | - | 60 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [highs 1.16.1](road-17-control-rural-us60--highs.json) | solver | 5,914 | 0.75% | 138.999999 | 300.1 | 2 | time limit reached | 2026-12-31 | Transportation+AI Lab, Arizona State University |
