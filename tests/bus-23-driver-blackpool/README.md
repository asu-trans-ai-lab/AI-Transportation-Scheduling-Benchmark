# Whole days for the bus drivers of Blackpool Transport

*Number 2100331-T23-0-01. Bus, drivers, network; Blackpool, England. Kind of model: choose columns. S2 cells: Fleetwood Ferry `487b5c4c`, Knott End Ferry Car Park `487b5db4`, St Chads Church `487b42e4`, Cleveleys Bus Station `487b5cac` and 14 more in `test.json`*

762 bus trips run on 2026-12-30, a Wednesday. A driver takes trips one after the other and ends the day where it began. A driver may also ride along on a trip that somebody else drives. Which driver is on which trips, so that as few drivers as possible come to work?

## Rules

- Every trip of `run.csv` gets at least one driver. If a trip has several drivers, one runs it and the others ride along; for them it is work too.
- The next trip of a driver starts at the station where its last one ended, at least `shortest_break` minutes later.
- A driver ends its day at the station where it began.
- From signing on to signing off a day lasts at most `longest_day` minutes. If the driver has a rest of at least `long_rest` minutes in between at the station where it began, the day may last `longest_day_with_rest` minutes.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `shortest_break` | 5 | minutes | shortest time between two trips of a driver |
| `sign_on_and_off` | 30 | minutes | time for signing on before the first trip and signing off after the last one, together |
| `longest_day` | 600 | minutes | longest day of a driver, from signing on to signing off |
| `long_rest` | 180 | minutes | a rest at home of at least this length makes the day a day with a long rest |
| `longest_day_with_rest` | 780 | minutes | longest day of a driver that has a long rest at home in between |

## Tables

**`run.csv`**, 762 rows: the trips of the day

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the trip |
| `line` | text |  | its line |
| `origin` | text |  | station where it starts |
| `destination` | text |  | station where it ends |
| `departure_min` | whole number | minutes after midnight | it leaves then, rounded down |
| `arrival_min` | whole number | minutes after midnight | it arrives then, rounded up |

## Hand in

A CSV file with the header `trip_id,crew`, one row for each driver on each trip:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the trip |
| `crew` | whole number |  | number of the driver |

**Value (smaller is better):** drivers.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 141.

```bash
python grade.py bus-23-driver-blackpool answer.csv
```

## What is real, what is not

- Real: trips, times and stops of the timetable.
- Chosen or made up: all rules of work: a day of at most 10 hours, or 13 with a rest of 3 hours at home. They look like rules of real drivers, and every place has its own.
- Chosen or made up: a driver may begin at any place where a trip starts; an operator has fixed depots.
- Chosen or made up: meals, days off, spare drivers and trips by car are left out.
- Chosen or made up: 13 of the 775 trips cannot be reached, or not be left again, on a legal day with the trips of this timetable; they are left out. An operator sends the driver by car or with an empty bus.

## Sources and terms

- Timetable (GTFS) of Blackpool Transport, feed mdb-1930 in the Mobility Database on 1 January 2027; the trips of one day are taken from it. Terms: Open Government Licence 3.0 (United Kingdom), https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/.

## Papers on this question

- Caprara, Fischetti, Toth, Vigo, Guida (1997), Algorithms for railway crew management, Mathematical Programming, [10.1007/bf02614314](https://doi.org/10.1007/bf02614314)

## A picture

[The best stored plan as a picture](../../pictures/bus-23-driver-blackpool.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to Blackpool Transport. The operator took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
