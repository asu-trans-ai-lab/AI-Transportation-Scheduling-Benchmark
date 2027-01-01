# Every open program on every test, 60 seconds and 1 thread each

44 stored plans graded again, 16 proofs of lower bounds counted again: every value is the same. The runs were made on 31 December 2026 and 1 January 2027, on the same kind of machine.

Machine: Intel(R) Xeon(R) Processor @ 2.30GHz, 2 cores, Python 3.13.18. Written by `python replicate.py --seconds 60`; run it yourself.

Smaller is better. **Bold**: the best known value. *Gap*: (plan - the program's own lower bound) / plan. *Closed*: the two meet, so the program has proven its plan. *No floor*: the program gives no lower bound, or none yet. A plan counts only if the judge finds it legal.

| Test | Best known | highs 1.16.1 | scip 10.01 | cbc devel | glpk 5.0 | cpsat 9.15.6755 | heuristic 1 | whole days 1 | crew days 1 | crowded line 1 | phase-time walk 1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [airport-gates-san-francisco](../tests/airport-gates-san-francisco) | 29,019 | **29,019**, closed, 0 s | **29,019**, closed, 0 s | **29,019**, closed, 0 s | **29,019**, closed, 0 s | **29,019**, closed, 0 s | 29,025, no floor, 54 s |  |  |  |  |
| [bus-15-vehicle-phoenix](../tests/bus-15-vehicle-phoenix) | 591,462 | **591,462**, closed, 6 s | **591,462**, closed, 32 s | **591,462**, closed, 19 s | no plan, 60 s | no plan, 61 s | 637,716, no floor, 0 s |  |  |  |  |
| [freight-03-blocks-ras2026](../tests/freight-03-blocks-ras2026) | 7,691,879 | **7.69 million**, closed, 14 s | **7.69 million**, closed, 21 s | **7.69 million**, closed, 57 s | 8.31 million, gap 43%, 61 s | 8.71 million, gap over 100%, 60 s | 15.64 million, no floor, 54 s |  |  |  |  |
| [freight-03-blocks-ras2026-large](../tests/freight-03-blocks-ras2026-large) | 20,023,671 | 20.07 million, gap 1.78%, 60 s | 20.43 million, gap 3.19%, 60 s | 20.13 million, gap 3.10%, 60 s | 24.08 million, gap 26%, 88 s | 40.63 million, gap over 100%, 60 s | 33.37 million, no floor, 54 s |  |  |  |  |
| [freight-06-time-bluefield](../tests/freight-06-time-bluefield) | 285 | 307, gap 28%, 61 s | no plan, 60 s | 294, gap 26%, 60 s | no plan, 79 s | 347, gap 99%, 60 s | 428, no floor, 54 s |  |  |  |  |
| [freight-06-time-clovis](../tests/freight-06-time-clovis) | 375 | 439, gap 30%, 86 s | no plan, 64 s | no plan, 60 s | no plan, 118 s | 514, gap 100%, 60 s | 466, no floor, 54 s |  |  |  |  |
| [freight-06-time-waynoka](../tests/freight-06-time-waynoka) | 240 | 280, gap 36%, 60 s | no plan, 61 s | 257, gap 32%, 60 s | no plan, 77 s | 263, gap 98%, 60 s | 262, no floor, 54 s |  |  |  |  |
| [metro-05-time-station](../tests/metro-05-time-station) | 139,732.2 | **139,732**, closed, 5 s | **139,732**, closed, 10 s | **139,732**, closed, 3 s | no plan, 60 s | 185,847, gap 30%, 61 s | **139,732**, no floor, 54 s |  |  |  |  |
| [metro-06-time-line](../tests/metro-06-time-line) | 1,239,075 | 6.35 million, gap 81%, 60 s | 2.21 million, gap 55%, 60 s | 2.38 million, no floor, 53 s | no plan, 62 s | no plan, 60 s | 1.25 million, no floor, 54 s |  |  | **1.24 million**, closed, 7 s |  |
| [metro-09-track-yard](../tests/metro-09-track-yard) | 130 | **130**, closed, 37 s | 131, gap 1.02%, 60 s | **130**, closed, 40 s | no plan, 61 s | **130**, closed, 2 s | **130**, no floor, 54 s |  |  |  |  |
| [metro-13-vehicle-station](../tests/metro-13-vehicle-station) | 1,023 | **1,023**, closed, 3 s | **1,023**, closed, 1 s | **1,023**, closed, 6 s | 1,029, gap 3.68%, 60 s | **1,023**, closed, 12 s | **1,023**, no floor, 54 s |  |  |  |  |
| [metro-17-control-station](../tests/metro-17-control-station) | 79,431.4195 | **79,431.4**, closed, 0 s | **79,431.4**, closed, 0 s | **79,431.4**, closed, 0 s | **79,431.4**, closed, 0 s | **79,431.4**, closed, 2 s | 79,439.4, no floor, 0 s |  |  |  |  |
| [metro-21-driver-station](../tests/metro-21-driver-station) | 58 | **58**, closed, 0 s | **58**, closed, 0 s | **58**, closed, 0 s | **58**, closed, 0 s | **58**, closed, 0 s | **58**, no floor, 0 s |  |  |  |  |
| [metro-23-driver-network](../tests/metro-23-driver-network) | 116 | 632, gap 84%, 60 s | 563, gap over 100%, 60 s | 139, gap 28%, 61 s | no plan, 87 s | no plan, 60 s | 119, no floor, 54 s | **116**, closed, 10 s |  |  |  |
| [rail-23-crew-boston](../tests/rail-23-crew-boston) | 98 | 100, no floor, 60 s | 101, no floor, 60 s | 100, no floor, 60 s | 103, no floor, 60 s | 151, no floor, 60 s | 124, no floor, 54 s |  | **98**, closed, 3 s |  |  |
| [road-17-control-mill-us60](../tests/road-17-control-mill-us60) | 33,218 | 52,872, gap 75%, 60 s | 52,722, gap 74%, 60 s | 48,736, gap 98%, 60 s | 51,622, gap 98%, 62 s | 52,494, gap 100%, 60 s | 33,672, no floor, 54 s |  |  |  | **33,218**, gap 18%, 58 s |
| [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | 50,866 | no plan, 60 s | no plan, 60 s | no plan, 60 s | no plan, 60 s | no plan, 61 s | 58,032, no floor, 54 s |  |  |  | 51,260, gap 48%, 58 s |
| [road-17-control-rural-us60](../tests/road-17-control-rural-us60) | 5,870 | 5,978, gap 50%, 60 s | 5,914, gap 62%, 60 s | 5,992, gap 79%, 60 s | 6,234, gap 98%, 60 s | 6,200, gap 83%, 60 s | 5,948, no floor, 54 s |  |  |  | **5,870**, closed, 3 s |

| Program | Tests with a plan | Best known value reached | Closed: plan and floor meet | Mean distance to the best known value | Seconds in all |
| --- | --- | --- | --- | --- | --- |
| highs | 17 of 18 | 8 | 8 | 18.9% | 694 |
| scip | 14 of 18 | 7 | 7 | 31.5% | 732 |
| cbc | 16 of 18 | 8 | 8 | 17.3% | 723 |
| glpk | 9 of 18 | 3 | 3 | 54.0% | 1,056 |
| cpsat | 14 of 18 | 5 | 5 | 34.3% | 801 |
| heuristic | 18 of 18 | 4 | 0 | 11.0% | 811 |
| whole days | 1 of 1 | 1 | 1 | 0.0% | 10 |
| crew days | 1 of 1 | 1 | 1 | 0.0% | 3 |
| crowded line | 1 of 1 | 1 | 1 | 0.0% | 7 |
| phase-time walk | 3 of 3 | 2 | 1 | 0.3% | 119 |

*Mean distance*: (plan - best known value) / plan, and 100% for a test without a plan.

**This is no ranking of solvers.** A few tests, one short time limit and one thread say little about a solver in general: OR-Tools CP-SAT, for example, is made for many threads. It says which of these tests are easy, which are hard, and for whom.
