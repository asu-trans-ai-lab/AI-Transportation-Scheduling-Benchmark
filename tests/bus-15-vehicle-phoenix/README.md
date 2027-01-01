# One day of all buses in Phoenix

*Number 40-T15-6-01. Bus, vehicles, network; Phoenix metropolitan area, Arizona. Kind of model: path. S2 cells: 27th Av/Baseline PNR `872b10ec`, Baseline Rd & 48th St `872b0f64`, Chandler PNR `872baa64`, Manistee Manor `872b6b0c` and 225 more in `test.json`*

7,440 bus trips run in the Phoenix area on a Wednesday, 15 November 2023. After a trip the vehicle waits for the next one, or it drives empty to another place. Which vehicle runs which trip, so that the day needs as few vehicles as possible and little empty driving?

## Rules

- Every trip of `trip.csv` gets one vehicle.
- Between two trips a vehicle rests at least `shortest_rest` minutes. If the next trip starts at another place, it also needs the minutes of `empty.csv`. A pair of places that is not in that table is too far.
- Places are terminals: stops of one station or less than 200 meters apart.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `cost_of_a_vehicle` | 1,000 | points | a vehicle that is used on this day |
| `shortest_rest` | 0 | minutes | shortest time between two trips of a vehicle |

## Tables

**`trip.csv`**, 7,440 rows: the trips of the day

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | name of the trip in the timetable |
| `line` | text |  | line |
| `from_place` | whole number |  | it starts here |
| `to_place` | whole number |  | it ends here |
| `start_minute` | whole number | minute | minute of the day, rounded down |
| `end_minute` | whole number | minute | minute of the day, rounded up |

**`place.csv`**, 229 rows: the terminals

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `place` | whole number |  | number of the place |
| `name` | text |  | name of one of its stops |
| `lat` | number | degrees | latitude |
| `lon` | number | degrees | longitude |

**`empty.csv`**, 4,672 rows: empty runs

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `from_place` | whole number |  | from |
| `to_place` | whole number |  | to |
| `minutes` | whole number | minutes | minutes of the empty run |

## Hand in

A CSV file with the header `trip_id,vehicle`, one row for each trip:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the trip |
| `vehicle` | whole number |  | number of the vehicle that runs it |

**Value (smaller is better):** 1000 for a vehicle, 1 for a minute of empty driving.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 751,000.

```bash
python grade.py bus-15-vehicle-phoenix answer.csv
```

For a solver: `python models/write.py bus-15-vehicle-phoenix` writes this test as a model file (MPS), `python models/gams_source.py bus-15-vehicle-phoenix` as complete GAMS source.

## What is real, what is not

- Real: trips, times and places of the timetable.
- Chosen or made up: a bus may leave at the minute in which it arrives; drivers want more.
- Chosen or made up: empty runs go at 30 km/h over 1.3 times the straight line, and none is longer than 20 minutes.
- Chosen or made up: every bus can run every line; in reality several cities, contractors, garages and sizes of buses share the region, so a real fleet is usually larger.
- Chosen or made up: garages, fuel, chargers, spare buses and drivers are left out.

## Sources and terms

- Timetable (GTFS) of Valley Metro and Phoenix Sky Harbor International Airport, version 3.9 of 12 September 2023, published by the City of Phoenix; read from https://github.com/asu-trans-ai-lab/GTFS2GMNS. Terms: Open Data Commons Attribution License (ODC-By) 1.0, as Transitland lists it (https://www.transit.land/feeds/f-9tb-valleymetro), https://phoenixopendata.com/dataset/valley-metro-bus-schedule.

## Papers on this question

- Bunte, Kliewer (2009), An overview on vehicle scheduling models, Public Transport, [10.1007/s12469-010-0018-5](https://doi.org/10.1007/s12469-010-0018-5)

## A picture

[The best stored plan as a picture](../../pictures/bus-15-vehicle-phoenix.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to an agency. Neither Valley Metro nor the City of Phoenix took part in it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
