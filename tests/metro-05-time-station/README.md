# Which train goes first into the tube

*Number 4001013-T05-5-01. Metro, timetable, station; San Francisco Bay Area. Kind of model: time steps. S2 cells: West Oakland `808f809c`*

Two branches of a metro meet in front of the tunnel under a bay (the tube). Some trains are late. In which order and when does each of the 259 trains of the day pass West Oakland?

## Rules

- No train passes before `ready_minute`.
- At least `minutes_between_trains` between two trains.
- Trains of the same branch keep the order of the table.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `minutes_between_trains` | 2 | minutes | shortest time between two trains |

## Tables

**`train.csv`**, 259 rows: the trains of the day, in the order of the timetable

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the train |
| `line` | text |  | its line |
| `branch` | text |  | north (Yellow, Red) or south (Green, Blue) |
| `planned_minute` | whole number | minutes after midnight | it should pass then |
| `ready_minute` | whole number | minutes after midnight | it is there and can pass |
| `riders_on_board` | number | riders | riders on the train |

## Hand in

A CSV file with the header `trip_id,minute`, one row for each of the 259 trains:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the train |
| `minute` | number | minutes after midnight | when it passes; part minutes are allowed |

**Value (smaller is better):** riders on board x minutes behind the timetable, summed.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 142,350.6.

```bash
python grade.py metro-05-time-station answer.csv
```

For a solver: `python models/write.py metro-05-time-station` writes this test as a model file (MPS), `python models/gams_source.py metro-05-time-station` as complete GAMS source.

## What is real, what is not

- Real: the weekday timetable of January 2024.
- Chosen or made up: the delays are made up: 30% of the trains are 1 to 12 minutes late (fixed seed).
- Chosen or made up: riders on board are simulated.

## Sources and terms

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024. Terms: developer license of the agency, https://www.bart.gov/schedules/developers/developer-license-agreement.
- Riders on board are simulated: the agency publishes no loads by train. Terms: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/.

## Papers on this question

- D'Ariano, Pacciarelli, Pranzo (2007), A branch and bound algorithm for scheduling trains in a railway network, European Journal of Operational Research, [10.1016/j.ejor.2006.10.034](https://doi.org/10.1016/j.ejor.2006.10.034)

## A picture

[The best stored plan as a picture](../../pictures/metro-05-time-station.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
