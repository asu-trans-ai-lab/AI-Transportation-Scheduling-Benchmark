# Whole days for the train crews of the regional trains BreizhGo

*Number 2-R23-0-01. Rail, drivers, network; Brittany, France. Kind of model: choose columns. S2 cells: Gare de Lille Flandres `47c2d58c`, Gare de Beauvais `47e7012c`, Gare de Amiens `47e7844c`, Gare de Le Tréport - Mers-les-Bains `47de016c` and 69 more in `test.json`*

1,263 trains run on 2027-01-13, a Wednesday. A crew takes trains one after the other and ends its day where it began. It may also ride along on a train that another crew runs. Which crew is on which trains, so that as few crews as possible come to work?

## Rules

- Every train of `run.csv` gets at least one crew. If a train has several crews, one runs it and the others ride along; for them it is work too.
- The next train of a crew starts at the station where its last one ended, at least `shortest_break` minutes later.
- A crew ends its day at the station where it began.
- From signing on to signing off a day lasts at most `longest_day` minutes. If the crew has a rest of at least `long_rest` minutes in between at the station where it began, the day may last `longest_day_with_rest` minutes.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `shortest_break` | 10 | minutes | shortest time between two trains of a crew |
| `sign_on_and_off` | 45 | minutes | time for signing on before the first train and signing off after the last one, together |
| `longest_day` | 720 | minutes | longest day of a crew, from signing on to signing off |
| `long_rest` | 240 | minutes | a rest at home of at least this length makes the day a day with a long rest |
| `longest_day_with_rest` | 960 | minutes | longest day of a crew that has a long rest at home in between |

## Tables

**`run.csv`**, 1,263 rows: the trains of the day

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the train |
| `line` | text |  | its line |
| `origin` | text |  | station where it starts |
| `destination` | text |  | station where it ends |
| `departure_min` | whole number | minutes after midnight | it leaves then, rounded down |
| `arrival_min` | whole number | minutes after midnight | it arrives then, rounded up |

## Hand in

A CSV file with the header `trip_id,crew`, one row for each crew on each train:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the train |
| `crew` | whole number |  | number of the crew |

**Value (smaller is better):** crews.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 447.

```bash
python grade.py rail-23-crew-brittany answer.csv
```

## What is real, what is not

- Real: trains, times and stations of the timetable; the 12 hours and the rest of 4 hours follow the federal rules for passenger train crews, 49 CFR 228.405, in a short form.
- Chosen or made up: 10 minutes between two trains, 45 minutes for signing on and off.
- Chosen or made up: a crew may begin at any station where a train starts; a railway has fixed home stations.
- Chosen or made up: one crew for each train; the number of people in it, days off, labor agreements, spare crews and trips by road are left out.
- Chosen or made up: 31 of the 1294 trains cannot be reached, or not be left again, on a legal day with the trains of this timetable; they are left out. A railway sends the crew by road or with an empty train.

## Sources and terms

- Timetable (GTFS) of the regional trains BreizhGo, feed tdg-81474 in the Mobility Database on 1 January 2027; the trips of one day are taken from it. Terms: Open Database License (ODbL) 1.0; the tables here keep this license, https://opendatacommons.org/licenses/odbl/1.0/.
- Hours of passenger train crews: Code of Federal Regulations, title 49, section 228.405. Used here for every railway, so that the tests can be compared; other countries have other rules. Terms: public law; only the numbers are used.

## Papers on this question

- Caprara, Fischetti, Toth, Vigo, Guida (1997), Algorithms for railway crew management, Mathematical Programming, [10.1007/bf02614314](https://doi.org/10.1007/bf02614314)

## A picture

[The best stored plan as a picture](../../pictures/rail-23-crew-brittany.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the regional trains BreizhGo. The operator took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
