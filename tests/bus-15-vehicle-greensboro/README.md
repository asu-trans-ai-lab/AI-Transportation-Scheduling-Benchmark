# One day of Piedmont Authority for Regional Transportation: how few buses?

*Number 410-T15-4-01. Bus, vehicles, network; Greensboro, North Carolina. Kind of model: path. S2 cells: Winston-Salem Transportation Center (L1) `8853ae44`, Kernersville Town Hall Park & Ride `885300cc`, Coble Transportation Center (B4) `88530484`, Greensboro Depot (Slip 17) `88531924` and 7 more in `test.json`*

245 bus trips run on 2027-01-13, a Wednesday. After a trip the bus waits for the next one, or it goes empty to another place. Which bus runs which trip, so that the day needs as few buses as possible and little empty running?

## Rules

- Every trip of `trip.csv` gets one vehicle.
- Between two trips a vehicle rests at least `shortest_rest` minutes. If the next trip starts at another place, it also needs the minutes of `empty.csv`. A pair of places that is not in that table is too far.
- Places are terminals: stops of one station or less than 200 meters apart.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `cost_of_a_vehicle` | 1,000 | points | a vehicle that is used on this day |
| `shortest_rest` | 0 | minutes | shortest time between two trips of a vehicle |

## Tables

**`trip.csv`**, 245 rows: the trips of the day

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | name of the trip in the timetable |
| `line` | text |  | line |
| `from_place` | whole number |  | it starts here |
| `to_place` | whole number |  | it ends here |
| `start_minute` | whole number | minute | minute of the day, rounded down |
| `end_minute` | whole number | minute | minute of the day, rounded up |

**`place.csv`**, 11 rows: the terminals

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `place` | whole number |  | number of the place |
| `name` | text |  | name of one of its stops |
| `lat` | number | degrees | latitude |
| `lon` | number | degrees | longitude |

**`empty.csv`**, 16 rows: empty runs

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

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 19,000.

```bash
python grade.py bus-15-vehicle-greensboro answer.csv
```

For a solver: `python models/write.py bus-15-vehicle-greensboro` writes this test as a model file (MPS), `python models/gams_source.py bus-15-vehicle-greensboro` as complete GAMS source.

## What is real, what is not

- Real: trips, times and places of the timetable.
- Chosen or made up: a vehicle rests 0 minutes at least.
- Chosen or made up: empty runs go at 30 km/h over 1.3 times the straight line, at most 60 minutes.
- Chosen or made up: depots, chargers, sizes of vehicles and drivers are left out.

## Sources and terms

- Timetable (GTFS) of Piedmont Authority for Regional Transportation, feed mdb-373 in the Mobility Database on 1 January 2027; the trips of one day are taken from it. Terms: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/.

## Papers on this question

- Bunte, Kliewer (2009), An overview on vehicle scheduling models, Public Transport, [10.1007/s12469-010-0018-5](https://doi.org/10.1007/s12469-010-0018-5)

## A picture

[The best stored plan as a picture](../../pictures/bus-15-vehicle-greensboro.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to Piedmont Authority for Regional Transportation. The operator took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
