# A new driver, or one who has rested

*Number 40010-T21-4-01. Metro, drivers, station; San Francisco Bay Area. Kind of model: matching. S2 cells: Bay Fair `808f91cc`, Berryessa / North San Jose `808fcc5c`, Concord `8085672c`, Daly City `808f7c3c` and 8 more in `test.json`*

At every terminal a driver gets off a train, rests, and takes another one. Which driver takes which of the 645 runs, so that as few drivers as possible start fresh?

## Rules

- A driver who arrives with one run can take one later run from the same station after `shortest_break` minutes.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `shortest_break` | 10 | minutes | shortest break of a driver |

## Tables

**`run.csv`**, 645 rows: the runs of the day

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the run |
| `line` | text |  | its line |
| `origin` | text |  | station where it starts |
| `destination` | text |  | station where it ends |
| `departure_min` | whole number | minutes after midnight | it starts then |
| `arrival_min` | whole number | minutes after midnight | it ends then |

## Hand in

A CSV file with the header `arrival_trip,departure_trip`, one row for each pair of runs that one driver takes one after the other:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `arrival_trip` | text |  | the run that ends |
| `departure_trip` | text |  | the next run of the same driver |

**Value (smaller is better):** runs that need a new driver.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 62.

```bash
python grade.py metro-21-driver-station answer.csv
```

For a solver: `python models/write.py metro-21-driver-station` writes this test as a model file (MPS), `python models/gams_source.py metro-21-driver-station` as complete GAMS source.

## What is real, what is not

- Real: the weekday timetable of January 2024, the break of the labor agreement.
- Chosen or made up: only the break counts here.
- Chosen or made up: nobody has a longest day here: in the best plan some drivers would work 21 hours. So the answer is no number of drivers for a real day; metro-23-driver-network has a longest day.

## Sources and terms

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024. Terms: developer license of the agency, https://www.bart.gov/schedules/developers/developer-license-agreement.
- Break of a driver: public labor agreement of the San Francisco Bay Area Rapid Transit District and ATU Local 1555. Terms: only the number is used.

## Papers on this question

- Smith, Wren (1988), A bus crew scheduling system using a set covering formulation, Transportation Research Part A, [10.1016/0191-2607(88)90022-2](https://doi.org/10.1016/0191-2607%2888%2990022-2)

## A picture

[The best stored plan as a picture](../../pictures/metro-21-driver-station.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
