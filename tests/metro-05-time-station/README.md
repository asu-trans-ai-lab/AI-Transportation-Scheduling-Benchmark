# Which train goes first into the tube

*timetable x station*

Two branches of a metro meet in front of the tunnel under a bay (the tube). Some trains are late. In which order and when does each of the 259 trains of the day pass West Oakland?

## Rules

- No train passes before `ready_minute`.
- At least `minutes_between_trains` between two trains.
- Trains of the same branch keep the order of the table.

Numbers (`rules.json`): minutes_between_trains = 2.

## Real, chosen, made up

- the delays are made up: 30% of the trains are 1 to 12 minutes late (fixed seed)
- riders on board are simulated

Real: the weekday timetable of January 2024.

## Tables

| File | Rows | Columns | |
| --- | --- | --- | --- |
| `train.csv` | 259 | trip_id, line, branch, planned_minute, ready_minute, riders_on_board | branch: north (Yellow, Red) or south (Green, Blue) |

## Hand in

A CSV file with the header `trip_id,minute`:

- `trip_id`: the train
- `minute`: when it passes; part minutes are allowed

**Value (smaller is better):** riders on board x minutes behind the timetable, summed.

`simple.csv` is a legal answer that a careful person finds quickly. Judge yours: `python grade.py metro-05-time-station answer.csv`

## Source and license

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024, under its developer license, https://www.bart.gov/schedules/developers/developer-license-agreement.
- Riders on board are simulated: the agency publishes no loads by train.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.
