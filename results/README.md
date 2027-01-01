# Results

This page is written from the files in this folder. Every value here was counted again by the judge, and every checked bound was counted again from its prices.

**How to read it.** The *value* of a plan is an upper bound on the best possible value. A *lower bound* is a floor that no plan can go below. If the two meet, the test is solved. *Lower bound, checked* is proven by a file in `results/proofs` with exact arithmetic, so nobody has to trust a solver. *Lower bound, reported* is the word of a solver. *Above the best*: 100% is the best value known for the test.

All open programs side by side, with the same minute and the same machine: [OPEN_PROGRAMS.md](OPEN_PROGRAMS.md).

## Where each test stands

| Test | Example answer | Best value | By | Lower bound, checked | Lower bound, reported | Status |
| --- | --- | --- | --- | --- | --- | --- |
| [airport-gates-atlanta](../tests/airport-gates-atlanta) | 97,000 | 87,116 | highs | 87,116 | 87,116 | solved, anybody can check it |
| [airport-gates-chicago-united](../tests/airport-gates-chicago-united) | 42,000 | 41,010 | highs | 41,010 | 41,010 | solved, anybody can check it |
| [airport-gates-denver](../tests/airport-gates-denver) | 52,000 | 52,000 | highs | 52,000 | 52,000 | solved, anybody can check it |
| [airport-gates-houston](../tests/airport-gates-houston) | 43,000 | 43,000 | highs | 43,000 | 43,000 | solved, anybody can check it |
| [airport-gates-new-york](../tests/airport-gates-new-york) | 18,000 | 16,047 | highs | 16,047 | 16,047 | solved, anybody can check it |
| [airport-gates-phoenix](../tests/airport-gates-phoenix) | 23,000 | 20,095 | highs | 20,095 | 20,095 | solved, anybody can check it |
| [airport-gates-san-francisco](../tests/airport-gates-san-francisco) | 31,000 | 29,019 | highs | 29,019 | 29,019 | solved, anybody can check it |
| [airport-gates-seattle](../tests/airport-gates-seattle) | 33,000 | 30,055 | highs | 30,055 | 30,055 | solved, anybody can check it |
| [bus-15-vehicle-angers](../tests/bus-15-vehicle-angers) | 356,000 | 240,735 | highs | 240,735 | 240,735 | solved, anybody can check it |
| [bus-15-vehicle-annecy](../tests/bus-15-vehicle-annecy) | 224,000 | 114,711 | highs | 114,711 | 114,711 | solved, anybody can check it |
| [bus-15-vehicle-besancon](../tests/bus-15-vehicle-besancon) | 380,000 | 195,333 | highs | 195,333 | 195,333 | solved, anybody can check it |
| [bus-15-vehicle-blackpool](../tests/bus-15-vehicle-blackpool) | 61,000 | 61,000 | highs | 61,000 | 61,000 | solved, anybody can check it |
| [bus-15-vehicle-brest](../tests/bus-15-vehicle-brest) | 179,000 | 112,513 | highs | 112,513 | 112,513 | solved, anybody can check it |
| [bus-15-vehicle-cannes](../tests/bus-15-vehicle-cannes) | 127,000 | 90,559 | highs | 90,559 | 90,559 | solved, anybody can check it |
| [bus-15-vehicle-dunedin](../tests/bus-15-vehicle-dunedin) | 142,000 | 81,460 | highs | 81,460 | 81,460 | solved, anybody can check it |
| [bus-15-vehicle-east-yorkshire](../tests/bus-15-vehicle-east-yorkshire) | 182,000 | 172,248 | highs | 172,248 | 172,248 | solved, anybody can check it |
| [bus-15-vehicle-jyvaskyla](../tests/bus-15-vehicle-jyvaskyla) | 214,000 | 131,138 | highs | 131,138 | 131,138 | solved, anybody can check it |
| [bus-15-vehicle-kumamoto](../tests/bus-15-vehicle-kumamoto) | 122,000 | 86,253 | highs | 86,253 | 86,253 | solved, anybody can check it |
| [bus-15-vehicle-levis](../tests/bus-15-vehicle-levis) | 209,000 | 81,427 | highs | 81,427 | 81,427 | solved, anybody can check it |
| [bus-15-vehicle-mulhouse](../tests/bus-15-vehicle-mulhouse) | 197,000 | 143,596 | highs | 143,596 | 143,596 | solved, anybody can check it |
| [bus-15-vehicle-nagasaki](../tests/bus-15-vehicle-nagasaki) | 352,000 | 168,850 | highs | 168,850 | 168,850 | solved, anybody can check it |
| [bus-15-vehicle-phoenix](../tests/bus-15-vehicle-phoenix) | 751,000 | 591,462 | highs, scip | 591,462 | 591,462 | solved, anybody can check it |
| [bus-15-vehicle-reims](../tests/bus-15-vehicle-reims) | 132,000 | 118,181 | highs | 118,181 | 118,181 | solved, anybody can check it |
| [bus-15-vehicle-tokyo](../tests/bus-15-vehicle-tokyo) | 1,043,000 | 879,610 | highs | 879,610 | 879,610 | solved, anybody can check it |
| [bus-15-vehicle-torun](../tests/bus-15-vehicle-torun) | 161,000 | 121,453 | highs | 121,453 | 121,453 | solved, anybody can check it |
| [bus-23-driver-amiens](../tests/bus-23-driver-amiens) | 267 | 205 | crew_days.py | 202 | 202 | open |
| [bus-23-driver-blackpool](../tests/bus-23-driver-blackpool) | 141 | 110 | crew_days.py | 108 | 108 | open |
| [bus-23-driver-dunedin](../tests/bus-23-driver-dunedin) | 183 | 144 | crew_days.py | 144 | 144 | solved, anybody can check it |
| [bus-23-driver-joensuu](../tests/bus-23-driver-joensuu) | 175 | 140 | crew_days.py | 139 | 139 | open |
| [bus-23-driver-levis](../tests/bus-23-driver-levis) | 169 | 117 | crew_days.py | 117 | 117 | solved, anybody can check it |
| [bus-23-driver-toyama](../tests/bus-23-driver-toyama) | 197 | 136 | crew_days.py | 136 | 136 | solved, anybody can check it |
| [bus-23-driver-troyes](../tests/bus-23-driver-troyes) | 176 | 126 | crew_days.py | 125 | 125 | open |
| [ferry-15-vehicle-kagoshima](../tests/ferry-15-vehicle-kagoshima) | 3,000 | 2,010 | highs | 2,010 | 2,010 | solved, anybody can check it |
| [ferry-15-vehicle-san-francisco](../tests/ferry-15-vehicle-san-francisco) | 17,000 | 12,124 | highs | 12,124 | 12,124 | solved, anybody can check it |
| [ferry-15-vehicle-sardinia](../tests/ferry-15-vehicle-sardinia) | 5,000 | 5,000 | highs | 5,000 | 5,000 | solved, anybody can check it |
| [ferry-15-vehicle-toba](../tests/ferry-15-vehicle-toba) | 5,000 | 4,004 | highs | 4,004 | 4,004 | solved, anybody can check it |
| [freight-03-blocks-east](../tests/freight-03-blocks-east) | 47,292,702 | 4,793,715.8 | highs | 3,886,687.7 | 4,793,715.8 | solved, 1 program says so |
| [freight-03-blocks-ras2026](../tests/freight-03-blocks-ras2026) | 52,852,181.6 | 7,691,879 | highs, scip | 4,713,019.8 | 7,691,879 | solved, 2 programs say so |
| [freight-03-blocks-ras2026-large](../tests/freight-03-blocks-ras2026-large) | 265,452,895.1 | 20,023,671 | highs, scip | 17,782,686.4 | 20,023,671 | solved, 2 programs say so |
| [freight-03-blocks-west](../tests/freight-03-blocks-west) | 683,013,966.8 | 22,351,330 | highs | 19,052,130.5 | 21,667,485.318049 | open |
| [freight-06-time-bluefield](../tests/freight-06-time-bluefield) | 428 | 285 | train_tree.py | - | 285 | solved, 1 program says so |
| [freight-06-time-champaign](../tests/freight-06-time-champaign) | 1,054 | 339 | train_state.py | - | 339 | solved, 1 program says so |
| [freight-06-time-clovis](../tests/freight-06-time-clovis) | 761 | 375 | train_tree.py | - | 375 | solved, 1 program says so |
| [freight-06-time-clovis-day](../tests/freight-06-time-clovis-day) | 17,461 | 9,477 | train_groups.py | - | 1,258 | open |
| [freight-06-time-columbia](../tests/freight-06-time-columbia) | 2,453 | 639 | train_state.py | - | 639 | solved, 1 program says so |
| [freight-06-time-crescent](../tests/freight-06-time-crescent) | 3,604 | 1,445 | train_groups.py | - | 1,190 | open |
| [freight-06-time-gulf](../tests/freight-06-time-gulf) | 716 | 397 | train_state.py | - | 397 | solved, 1 program says so |
| [freight-06-time-havre](../tests/freight-06-time-havre) | 621 | 146 | train_state.py | - | 146 | solved, 1 program says so |
| [freight-06-time-moffat](../tests/freight-06-time-moffat) | 1,023 | 256 | train_state.py | - | 256 | solved, 1 program says so |
| [freight-06-time-pittsburg](../tests/freight-06-time-pittsburg) | 548 | 352 | train_state.py | - | 352 | solved, 1 program says so |
| [freight-06-time-texas](../tests/freight-06-time-texas) | 1,608 | 826 | train_state.py | - | 826 | solved, 1 program says so |
| [freight-06-time-waynoka](../tests/freight-06-time-waynoka) | 846 | 240 | train_tree.py | - | 240 | solved, 1 program says so |
| [metro-01-riders-station](../tests/metro-01-riders-station) | 58.585859 | - |  | 0 | - | waits for answers; 0 is perfect |
| [metro-05-time-station](../tests/metro-05-time-station) | 142,350.6 | 139,732.2 | heuristic.py, highs, look_ahead.py, tunnel_prices.py | 139,732.2 | 139,732.2 | solved, anybody can check it |
| [metro-06-time-line](../tests/metro-06-time-line) | 2,107,284 | 1,239,075 | crowded_line.py | - | 1,239,075 | solved, 1 program says so |
| [metro-09-track-yard](../tests/metro-09-track-yard) | 946 | 130 | cp-sat, heuristic.py, highs | 24 | 130 | solved, 2 programs say so |
| [metro-13-vehicle-station](../tests/metro-13-vehicle-station) | 2,323 | 1,023 | heuristic.py, highs, van_proof.py | 1,023 | 1,023 | solved, anybody can check it |
| [metro-17-control-station](../tests/metro-17-control-station) | 83,623.5585 | 79,431.4195 | highs | 79,431.4195 | 79,431.4195 | solved, anybody can check it |
| [metro-21-driver-station](../tests/metro-21-driver-station) | 62 | 58 | heuristic.py, highs | 58 | 58 | solved, anybody can check it |
| [metro-23-driver-network](../tests/metro-23-driver-network) | 124 | 116 | driver_days.py | 116 | 116 | solved, anybody can check it |
| [metro-23-driver-rouen](../tests/metro-23-driver-rouen) | 54 | 47 | crew_days.py | 46 | 46 | open |
| [metro-23-driver-tokyo](../tests/metro-23-driver-tokyo) | 308 | 256 | crew_days.py | 252 | 252 | open |
| [rail-15-vehicle-eurostar](../tests/rail-15-vehicle-eurostar) | 29,000 | 29,000 | highs | 29,000 | 29,000 | solved, anybody can check it |
| [rail-15-vehicle-paris](../tests/rail-15-vehicle-paris) | 571,000 | 466,242 | highs | 466,242 | 466,242 | solved, anybody can check it |
| [rail-15-vehicle-provence](../tests/rail-15-vehicle-provence) | 118,000 | 116,162 | highs | 116,162 | 116,162 | solved, anybody can check it |
| [rail-15-vehicle-warsaw](../tests/rail-15-vehicle-warsaw) | 12,000 | 12,000 | highs | 12,000 | 12,000 | solved, anybody can check it |
| [rail-23-crew-boston](../tests/rail-23-crew-boston) | 129 | 98 | crew_days.py | 98 | 98 | solved, anybody can check it |
| [rail-23-crew-brittany](../tests/rail-23-crew-brittany) | 447 | 293 | crew_days.py | 291 | 291 | open |
| [rail-23-crew-eurostar](../tests/rail-23-crew-eurostar) | 45 | 38 | crew_days.py | 38 | 38 | solved, anybody can check it |
| [rail-23-crew-kumamoto](../tests/rail-23-crew-kumamoto) | 25 | 15 | crew_days.py | 15 | 15 | solved, anybody can check it |
| [rail-23-crew-paris](../tests/rail-23-crew-paris) | 183 | 119 | crew_days.py | 119 | 119 | solved, anybody can check it |
| [rail-23-crew-provence](../tests/rail-23-crew-provence) | 218 | 152 | crew_days.py | 150 | 150 | open |
| [rail-23-crew-warsaw](../tests/rail-23-crew-warsaw) | 27 | 22 | crew_days.py | 22 | 22 | solved, anybody can check it |
| [road-17-control-apache-rural](../tests/road-17-control-apache-rural) | 12,852 | 9,978 | light_prices.cpp | - | 9,978 | solved, 1 program says so |
| [road-17-control-baseline-i10](../tests/road-17-control-baseline-i10) | 31,668 | 17,682 | light_prices.cpp, phase_time_walk.cpp | - | 17,682 | solved, 2 programs say so |
| [road-17-control-broadway-52nd](../tests/road-17-control-broadway-52nd) | 26,748 | 19,322 | phase_time_walk.cpp | - | 19,322 | solved, 1 program says so |
| [road-17-control-broadway-frontage](../tests/road-17-control-broadway-frontage) | 18,494 | 12,554 | phase_time_walk.cpp | - | 12,554 | solved, 1 program says so |
| [road-17-control-broadway-rural](../tests/road-17-control-broadway-rural) | 61,806 | 48,126 | light_prices.cpp | - | 33,706 | open |
| [road-17-control-curry-mcclintock](../tests/road-17-control-curry-mcclintock) | 7,926 | 4,892 | light_prices.cpp, phase_time_walk.cpp | - | 4,892 | solved, 2 programs say so |
| [road-17-control-elliot-price](../tests/road-17-control-elliot-price) | 14,722 | 12,350 | phase_time_walk.cpp | - | 12,350 | solved, 1 program says so |
| [road-17-control-mcclintock-us60](../tests/road-17-control-mcclintock-us60) | 15,504 | 13,498 | light_prices.cpp, phase_time_walk.cpp | - | 13,498 | solved, 2 programs say so |
| [road-17-control-mill-5th](../tests/road-17-control-mill-5th) | 4,754 | 3,480 | light_prices.cpp, phase_time_walk.cpp | - | 3,480 | solved, 1 program says so |
| [road-17-control-mill-university](../tests/road-17-control-mill-university) | 19,038 | 13,078 | light_prices.cpp | - | 13,078 | solved, 1 program says so |
| [road-17-control-mill-us60](../tests/road-17-control-mill-us60) | 44,802 | 33,218 | phase_time_walk.cpp | 881.275555 | 33,218 | solved, 1 program says so |
| [road-17-control-priest-202](../tests/road-17-control-priest-202) | 21,706 | 12,028 | phase_time_walk.cpp | - | 12,028 | solved, 1 program says so |
| [road-17-control-priest-alameda](../tests/road-17-control-priest-alameda) | 7,498 | 4,916 | light_prices.cpp, phase_time_walk.cpp | - | 4,916 | solved, 1 program says so |
| [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | 62,286 | 50,866 | phase_time_walk.cpp | - | 41,058 | open |
| [road-17-control-rural-university](../tests/road-17-control-rural-university) | 27,338 | 21,284 | light_prices.cpp | - | 21,284 | solved, 1 program says so |
| [road-17-control-rural-us60](../tests/road-17-control-rural-us60) | 6,960 | 5,870 | phase_time_walk.py | 5,870 | 5,870 | solved, anybody can check it |
| [road-17-control-scottsdale-202](../tests/road-17-control-scottsdale-202) | 112,818 | 70,804 | light_prices.cpp | - | 50,126 | open |
| [tram-23-driver-angers](../tests/tram-23-driver-angers) | 88 | 63 | crew_days.py | 62 | 62 | open |
| [tram-23-driver-besancon](../tests/tram-23-driver-besancon) | 47 | 42 | crew_days.py | 42 | 42 | solved, anybody can check it |
| [tram-23-driver-brest](../tests/tram-23-driver-brest) | 49 | 43 | crew_days.py | 42 | 42 | open |
| [tram-23-driver-dijon](../tests/tram-23-driver-dijon) | 76 | 63 | crew_days.py | 62 | 62 | open |
| [tram-23-driver-kumamoto](../tests/tram-23-driver-kumamoto) | 68 | 50 | crew_days.py | 50 | 50 | solved, anybody can check it |
| [tram-23-driver-reims](../tests/tram-23-driver-reims) | 30 | 27 | crew_days.py | 27 | 27 | solved, anybody can check it |
| [tram-23-driver-tokyo](../tests/tram-23-driver-tokyo) | 89 | 71 | crew_days.py | 71 | 71 | solved, anybody can check it |
| [tram-23-driver-torun](../tests/tram-23-driver-torun) | 71 | 52 | crew_days.py | 50 | 50 | open |
| [tram-23-driver-toyama](../tests/tram-23-driver-toyama) | 54 | 43 | crew_days.py | 43 | 43 | solved, anybody can check it |

## airport-gates-atlanta

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-atlanta--highs.json) | solver | 87,116 | 0.00% | 87,116 | 0.7 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## airport-gates-chicago-united

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-chicago-united--highs.json) | solver | 41,010 | 0.00% | 41,010 | 0.3 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## airport-gates-denver

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-denver--highs.json) | solver | 52,000 | 0.00% | 52,000 | 0.2 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## airport-gates-houston

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-houston--highs.json) | solver | 43,000 | 0.00% | 43,000 | 0.2 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## airport-gates-new-york

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-new-york--highs.json) | solver | 16,047 | 0.00% | 16,047 | 0.2 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## airport-gates-phoenix

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-phoenix--highs.json) | solver | 20,095 | 0.00% | 20,095 | 0.3 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## airport-gates-san-francisco

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-san-francisco--highs.json) | solver | 29,019 | 0.00% | 29,019 | 0.1 | 1 | optimal | 2026-12-30 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](airport-gates-san-francisco--example-heuristic.json) | heuristic | 29,025 | 0.02% | - | 36 | 1 | time limit | 2026-12-30 | Transportation+AI Lab, Arizona State University |

## airport-gates-seattle

1000 for a gate, 1 for a minute moved.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](airport-gates-seattle--highs.json) | solver | 30,055 | 0.00% | 30,055 | 0.3 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-angers

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-angers--highs.json) | solver | 240,735 | 0.00% | 240,735 | 3.5 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-annecy

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-annecy--highs.json) | solver | 114,711 | 0.00% | 114,711 | 2.4 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-besancon

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-besancon--highs.json) | solver | 195,333 | 0.00% | 195,333 | 3.9 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-blackpool

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-blackpool--highs.json) | solver | 61,000 | 0.00% | 61,000 | 0.3 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-brest

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-brest--highs.json) | solver | 112,513 | 0.00% | 112,513 | 1.7 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-cannes

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-cannes--highs.json) | solver | 90,559 | 0.00% | 90,559 | 2.3 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-dunedin

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-dunedin--highs.json) | solver | 81,460 | 0.00% | 81,460 | 1.0 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-east-yorkshire

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-east-yorkshire--highs.json) | solver | 172,248 | 0.00% | 172,248 | 0.9 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-jyvaskyla

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-jyvaskyla--highs.json) | solver | 131,138 | 0.00% | 131,138 | 2.4 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-kumamoto

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-kumamoto--highs.json) | solver | 86,253 | 0.00% | 86,253 | 0.7 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-levis

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-levis--highs.json) | solver | 81,427 | 0.00% | 81,427 | 0.6 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-mulhouse

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-mulhouse--highs.json) | solver | 143,596 | 0.00% | 143,596 | 2.1 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-nagasaki

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-nagasaki--highs.json) | solver | 168,850 | 0.00% | 168,850 | 3.6 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-phoenix

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-phoenix--highs.json) | solver | 591,462 | 0.00% | 591,462 | 5.9 | 1 | optimal | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [scip 10.01](bus-15-vehicle-phoenix--scip.json) | solver | 591,462 | 0.00% | - | 35.9 | 1 | optimal | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-reims

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-reims--highs.json) | solver | 118,181 | 0.00% | 118,181 | 3.2 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-tokyo

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-tokyo--highs.json) | solver | 879,610 | 0.00% | 879,610 | 152.0 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-15-vehicle-torun

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](bus-15-vehicle-torun--highs.json) | solver | 121,453 | 0.00% | 121,453 | 6.0 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-23-driver-amiens

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](bus-23-driver-amiens--whole-days.json) | heuristic | 205 | 0.00% | 202 | 148 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-23-driver-blackpool

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](bus-23-driver-blackpool--whole-days.json) | heuristic | 110 | 0.00% | 108 | 97 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-23-driver-dunedin

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](bus-23-driver-dunedin--whole-days.json) | exact method | 144 | 0.00% | 144 | 51 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-23-driver-joensuu

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](bus-23-driver-joensuu--whole-days.json) | heuristic | 140 | 0.00% | 139 | 14 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-23-driver-levis

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](bus-23-driver-levis--whole-days.json) | exact method | 117 | 0.00% | 117 | 31 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-23-driver-toyama

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](bus-23-driver-toyama--whole-days.json) | exact method | 136 | 0.00% | 136 | 36 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## bus-23-driver-troyes

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](bus-23-driver-troyes--whole-days.json) | heuristic | 126 | 0.00% | 125 | 171 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## ferry-15-vehicle-kagoshima

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](ferry-15-vehicle-kagoshima--highs.json) | solver | 2,010 | 0.00% | 2,010 | 0.1 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## ferry-15-vehicle-san-francisco

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](ferry-15-vehicle-san-francisco--highs.json) | solver | 12,124 | 0.00% | 12,124 | 0.1 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## ferry-15-vehicle-sardinia

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](ferry-15-vehicle-sardinia--highs.json) | solver | 5,000 | 0.00% | 5,000 | 0.1 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## ferry-15-vehicle-toba

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](ferry-15-vehicle-toba--highs.json) | solver | 4,004 | 0.00% | 4,004 | 0.1 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-03-blocks-east

Dollars above the car-miles that nobody can avoid: extra miles, sorting, blocks, and cars that stay behind.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](freight-03-blocks-east--highs.json) | solver | 4,793,715.8 | 0.00% | 3,886,687.7 | 0.9 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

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

## freight-03-blocks-west

Dollars above the car-miles that nobody can avoid: extra miles, sorting, blocks, and cars that stay behind.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](freight-03-blocks-west--highs.json) | solver | 22,351,330 | 0.00% | 19,052,130.5 | 2700.8 | 1 | time limit reached | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-bluefield

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_tree.py 1](freight-06-time-bluefield--train-runs.json) | exact method | 285 | 0.00% | - | 660 | 4 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](freight-06-time-bluefield--example-heuristic.json) | heuristic | 428 | 50.18% | - | 60 | 1 | time limit | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-champaign

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_state.py 1](freight-06-time-champaign--state-program.json) | exact method | 339 | 0.00% | - | 75 | 1 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-clovis

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_tree.py 1](freight-06-time-clovis--train-runs.json) | exact method | 375 | 0.00% | - | 4200 | 4 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](freight-06-time-clovis--example-heuristic.json) | heuristic | 519 | 38.40% | - | 60 | 1 | time limit | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-clovis-day

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_groups.py 1](freight-06-time-clovis-day--groups-of-trains.json) | heuristic | 9,477 | 0.00% | - | 0 | 1 | a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-columbia

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_state.py 1](freight-06-time-columbia--state-program.json) | exact method | 639 | 0.00% | - | 429 | 1 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-crescent

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_groups.py 1](freight-06-time-crescent--groups-of-trains.json) | heuristic | 1,445 | 0.00% | - | 0 | 1 | a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-gulf

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_state.py 1](freight-06-time-gulf--state-program.json) | exact method | 397 | 0.00% | - | 36 | 1 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-havre

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_state.py 1](freight-06-time-havre--state-program.json) | exact method | 146 | 0.00% | - | 33 | 1 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-moffat

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_state.py 1](freight-06-time-moffat--state-program.json) | exact method | 256 | 0.00% | - | 33 | 1 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-pittsburg

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_state.py 1](freight-06-time-pittsburg--state-program.json) | exact method | 352 | 0.00% | - | 32 | 1 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## freight-06-time-texas

Minutes that all trains wait.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [train_state.py 1](freight-06-time-texas--state-program.json) | exact method | 826 | 0.00% | - | 128 | 1 | no better plan exists | 2027-01-01 | Transportation+AI Lab, Arizona State University |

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

## metro-23-driver-rouen

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](metro-23-driver-rouen--whole-days.json) | heuristic | 47 | 0.00% | 46 | 81 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## metro-23-driver-tokyo

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](metro-23-driver-tokyo--whole-days.json) | heuristic | 256 | 0.00% | 252 | 538 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-15-vehicle-eurostar

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](rail-15-vehicle-eurostar--highs.json) | solver | 29,000 | 0.00% | 29,000 | 0.1 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-15-vehicle-paris

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](rail-15-vehicle-paris--highs.json) | solver | 466,242 | 0.00% | 466,242 | 14.1 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-15-vehicle-provence

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](rail-15-vehicle-provence--highs.json) | solver | 116,162 | 0.00% | 116,162 | 0.5 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-15-vehicle-warsaw

1000 for a vehicle, 1 for a minute of empty driving.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [highs 1.16.1](rail-15-vehicle-warsaw--highs.json) | solver | 12,000 | 0.00% | 12,000 | 0.1 | 1 | optimal | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-23-crew-boston

Crews.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 1](rail-23-crew-boston--whole-days.json) | exact method | 98 | 0.00% | 98 | 3 | 1 | plan and lower bound meet | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](rail-23-crew-boston--example-heuristic.json) | heuristic | 124 | 26.53% | - | 54 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## rail-23-crew-brittany

Crews.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](rail-23-crew-brittany--whole-days.json) | heuristic | 293 | 0.00% | 291 | 85 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-23-crew-eurostar

Crews.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](rail-23-crew-eurostar--whole-days.json) | exact method | 38 | 0.00% | 38 | 0 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-23-crew-kumamoto

Crews.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](rail-23-crew-kumamoto--whole-days.json) | exact method | 15 | 0.00% | 15 | 1 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-23-crew-paris

Crews.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](rail-23-crew-paris--whole-days.json) | exact method | 119 | 0.00% | 119 | 327 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-23-crew-provence

Crews.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](rail-23-crew-provence--whole-days.json) | heuristic | 152 | 0.00% | 150 | 24 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## rail-23-crew-warsaw

Crews.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](rail-23-crew-warsaw--whole-days.json) | exact method | 22 | 0.00% | 22 | 3 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-apache-rural

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-apache-rural--light-prices.json) | exact method | 9,978 | 0.00% | - | 6 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-baseline-i10

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-baseline-i10--light-prices.json) | exact method | 17,682 | 0.00% | - | 44 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [phase_time_walk.cpp 1](road-17-control-baseline-i10--phase-time-walk.json) | exact method | 17,682 | 0.00% | - | 54 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-broadway-52nd

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.cpp 1](road-17-control-broadway-52nd--phase-time-walk.json) | exact method | 19,322 | 0.00% | - | 170 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-broadway-frontage

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.cpp 1](road-17-control-broadway-frontage--phase-time-walk.json) | exact method | 12,554 | 0.00% | - | 58 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-broadway-rural

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 0](road-17-control-broadway-rural--light-prices-first.json) | heuristic | 48,126 | 0.00% | - | 22 | 2 | walk finished, not every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [light_prices.cpp 1](road-17-control-broadway-rural--light-prices.json) | heuristic | 48,284 | 0.33% | - | 1295 | 2 | time limit of the prices; the last walk kept 4,000 plans a node | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-curry-mcclintock

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-curry-mcclintock--light-prices.json) | exact method | 4,892 | 0.00% | - | 3 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [phase_time_walk.cpp 1](road-17-control-curry-mcclintock--phase-time-walk.json) | exact method | 4,892 | 0.00% | - | 18 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-elliot-price

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.cpp 1](road-17-control-elliot-price--phase-time-walk.json) | exact method | 12,350 | 0.00% | - | 29 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-mcclintock-us60

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-mcclintock-us60--light-prices.json) | exact method | 13,498 | 0.00% | - | 4 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [phase_time_walk.cpp 1](road-17-control-mcclintock-us60--phase-time-walk.json) | exact method | 13,498 | 0.00% | - | 54 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-mill-5th

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-mill-5th--light-prices.json) | exact method | 3,480 | 0.00% | - | 4 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [phase_time_walk.cpp 1](road-17-control-mill-5th--phase-time-walk.json) | heuristic | 3,480 | 0.00% | - | 34 | 2 | walk finished, not every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-mill-university

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-mill-university--light-prices.json) | exact method | 13,078 | 0.00% | - | 55 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-mill-us60

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.cpp 1](road-17-control-mill-us60--phase-time-walk.json) | exact method | 33,218 | 0.00% | - | 63 | 2 | every plan covered | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](road-17-control-mill-us60--example-heuristic.json) | heuristic | 33,594 | 1.13% | - | 60 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [highs 1.16.1](road-17-control-mill-us60--highs.json) | solver | 37,270 | 12.20% | 881.275555 | 300.2 | 2 | time limit reached | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## road-17-control-priest-202

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.cpp 1](road-17-control-priest-202--phase-time-walk.json) | exact method | 12,028 | 0.00% | - | 30 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-priest-alameda

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-priest-alameda--light-prices.json) | exact method | 4,916 | 0.00% | - | 5 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [phase_time_walk.cpp 1](road-17-control-priest-alameda--phase-time-walk.json) | heuristic | 4,916 | 0.00% | - | 25 | 2 | walk finished, not every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-rural-southern

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.cpp 1](road-17-control-rural-southern--phase-time-walk.json) | heuristic | 50,866 | 0.00% | - | 502 | 2 | walk finished, not every plan covered | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [light_prices.cpp 1](road-17-control-rural-southern--light-prices.json) | heuristic | 51,546 | 1.34% | - | 1295 | 2 | time limit of the prices; the last walk kept 4,000 plans a node | 2027-01-01 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](road-17-control-rural-southern--example-heuristic.json) | heuristic | 58,112 | 14.25% | - | 60 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## road-17-control-rural-university

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-rural-university--light-prices.json) | exact method | 21,284 | 0.00% | - | 99 | 2 | every plan covered | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## road-17-control-rural-us60

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [phase_time_walk.py 1](road-17-control-rural-us60--phase-time-walk.json) | exact method | 5,870 | 0.00% | 5,870 | 1.3 | 1 | every plan covered | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [heuristic.py 1](road-17-control-rural-us60--example-heuristic.json) | heuristic | 5,910 | 0.68% | - | 60 | 1 | time limit | 2026-12-31 | Transportation+AI Lab, Arizona State University |
| [highs 1.16.1](road-17-control-rural-us60--highs.json) | solver | 5,914 | 0.75% | 138.999999 | 300.1 | 2 | time limit reached | 2026-12-31 | Transportation+AI Lab, Arizona State University |

## road-17-control-scottsdale-202

Seconds that all cars wait at the stop lines.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [light_prices.cpp 1](road-17-control-scottsdale-202--light-prices.json) | heuristic | 70,804 | 0.00% | - | 1295 | 2 | time limit of the prices; the last walk kept 4,000 plans a node | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-angers

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-angers--whole-days.json) | heuristic | 63 | 0.00% | 62 | 152 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-besancon

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-besancon--whole-days.json) | exact method | 42 | 0.00% | 42 | 17 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-brest

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-brest--whole-days.json) | heuristic | 43 | 0.00% | 42 | 39 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-dijon

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-dijon--whole-days.json) | heuristic | 63 | 0.00% | 62 | 52 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-kumamoto

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-kumamoto--whole-days.json) | exact method | 50 | 0.00% | 50 | 25 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-reims

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-reims--whole-days.json) | exact method | 27 | 0.00% | 27 | 23 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-tokyo

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-tokyo--whole-days.json) | exact method | 71 | 0.00% | 71 | 16 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-torun

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-torun--whole-days.json) | heuristic | 52 | 0.00% | 50 | 32 | 1 | columns complete, a gap stays | 2027-01-01 | Transportation+AI Lab, Arizona State University |

## tram-23-driver-toyama

Drivers.

| Program | Kind | Value | Above the best | Lower bound, checked | Seconds | Threads | Ended | Date | By |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [crew_days.py 2](tram-23-driver-toyama--whole-days.json) | exact method | 43 | 0.00% | 43 | 13 | 1 | plan and lower bound meet | 2027-01-01 | Transportation+AI Lab, Arizona State University |
