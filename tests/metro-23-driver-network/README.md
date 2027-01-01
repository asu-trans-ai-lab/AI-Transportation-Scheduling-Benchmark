# Whole days for the drivers of a railway

*Number 40010-T23-5-01. Metro, drivers, network; San Francisco Bay Area. Kind of model: choose columns. S2 cells: Bay Fair `808f91cc`, Berryessa / North San Jose `808fcc5c`, Concord `8085672c`, Daly City `808f7c3c` and 8 more in `test.json`*

645 runs leave the terminals of a metro on a weekday. A driver takes runs one after the other: the next one starts where the last one ended, and after a break. Nobody works longer than ten hours. Which driver takes which runs, so that as few drivers as possible come to work?

## Rules

- Every run of `run.csv` gets one driver.
- The next run of a driver starts at the station where the last one ended, at least `shortest_break` minutes later.
- From the start of the first run to the end of the last one a driver works at most `longest_day` minutes.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `shortest_break` | 10 | minutes | shortest break of a driver |
| `longest_day` | 600 | minutes | longest day of a driver, from the first departure to the last arrival |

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

A CSV file with the header `trip_id,driver`, one row for each run:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the run |
| `driver` | whole number |  | number of the driver |

**Value (smaller is better):** drivers.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 124.

```bash
python grade.py metro-23-driver-network answer.csv
```

For a solver: `python models/write.py metro-23-driver-network` writes this test as a model file (MPS), `python models/gams_source.py metro-23-driver-network` as complete GAMS source.

## What is real, what is not

- Real: the weekday timetable of January 2024, the break of the labor agreement.
- Chosen or made up: the longest day of 10 hours; the labor agreement has more rules, for example on overtime, on split days and on meals.
- Chosen or made up: a driver may begin at one station and end the day at another one.
- Chosen or made up: signing on, preparing a train, riding as a passenger and spare drivers are left out, so an agency needs more drivers than the answer says.

## Sources and terms

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024. Terms: developer license of the agency, https://www.bart.gov/schedules/developers/developer-license-agreement.
- Break of a driver: public labor agreement of the San Francisco Bay Area Rapid Transit District and ATU Local 1555. Terms: only the number is used.

## Papers on this question

- Desrochers, Soumis (1989), A column generation approach to the urban transit crew scheduling problem, Transportation Science, [10.1287/trsc.23.1.1](https://doi.org/10.1287/trsc.23.1.1)
- Smith, Wren (1988), A bus crew scheduling system using a set covering formulation, Transportation Research Part A, [10.1016/0191-2607(88)90022-2](https://doi.org/10.1016/0191-2607%2888%2990022-2)

## A picture

[The best stored plan as a picture](../../pictures/metro-23-driver-network.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
