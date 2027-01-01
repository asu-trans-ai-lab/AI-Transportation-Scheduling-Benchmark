# Hold a train to even out the gaps

*Number 4001002-T17-4-01. Metro, control, station; San Francisco Bay Area. Kind of model: path. S2 cells: Pittsburg / Bay Point `80855c4c`*

Yellow Line trains reach Pittsburg/Bay Point, some of them late, so that a crowd meets one train and the next one runs half empty. How long is each of the 108 trains toward San Francisco held there?

## Rules

- A train leaves `hold_minutes` after `ready_minute`: whole minutes, 0 to `longest_hold`.
- Two trains leave at least `minutes_between_trains` apart, in the order of the table.
- Riders on board lose the minutes of the hold.
- Riders further on come evenly: for every train they wait `riders_a_minute_further_on` x (gap to the train before)² / 2. The gap of the first train is `first_gap` plus its hold.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `longest_hold` | 8 | minutes | longest hold |
| `minutes_between_trains` | 2 | minutes | shortest gap between two trains |
| `first_gap` | 20 | minutes | gap in front of the first train, without its hold |

## Tables

**`train.csv`**, 108 rows: the trains, in the order in which they leave

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the train |
| `planned_minute` | whole number | minutes after midnight | it should leave then |
| `ready_minute` | whole number | minutes after midnight | it can leave then |
| `riders_on_board` | number | riders | riders on the train |
| `riders_a_minute_further_on` | number | riders a minute | riders who come to the stations further on |

## Hand in

A CSV file with the header `trip_id,hold_minutes`, one row for each of the 108 trains:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `trip_id` | text |  | the train |
| `hold_minutes` | whole number | minutes | 0 to 8 |

**Value (smaller is better):** minutes lost by all riders.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 83,623.5585.

```bash
python grade.py metro-17-control-station answer.csv
```

For a solver: `python models/write.py metro-17-control-station` writes this test as a model file (MPS), `python models/gams_source.py metro-17-control-station` as complete GAMS source.

## What is real, what is not

- Real: the weekday timetable of January 2024, the riders of 14 November 2024.
- Chosen or made up: 30% of the trains are 1 to 12 minutes late, made up (fixed seed).
- Chosen or made up: riders on board are simulated.
- Chosen or made up: every gap at this station stays the same further on.

## Sources and terms

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024. Terms: developer license of the agency, https://www.bart.gov/schedules/developers/developer-license-agreement.
- Riders: hourly counts between stations of the San Francisco Bay Area Rapid Transit District. Terms: Creative Commons Attribution License, https://www.bart.gov/about/reports/ridership.
- Riders on board are simulated: the agency publishes no loads by train. Terms: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/.

## Papers on this question

- Daganzo (2009), A headway-based approach to eliminate bus bunching, Transportation Research Part B, [10.1016/j.trb.2009.04.002](https://doi.org/10.1016/j.trb.2009.04.002)
- Cats, Larijani, Koutsopoulos, Burghout (2011), Impacts of holding control strategies on transit performance, Transportation Research Record, [10.3141/2216-06](https://doi.org/10.3141/2216-06)

## A picture

[The best stored plan as a picture](../../pictures/metro-17-control-station.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
