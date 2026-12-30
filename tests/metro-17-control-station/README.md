# Hold a train to even out the gaps

*control x station*

Yellow Line trains reach Pittsburg/Bay Point, some of them late, so that a crowd meets one train and the next one runs half empty. How long is each of the 108 trains toward San Francisco held there?

## Rules

- A train leaves `hold_minutes` after `ready_minute`: whole minutes, 0 to `longest_hold`.
- Two trains leave at least `minutes_between_trains` apart, in the order of the table.
- Riders on board lose the minutes of the hold.
- Riders further on come evenly: for every train they wait `riders_a_minute_further_on` x (gap to the train before)² / 2. The gap of the first train is `first_gap` plus its hold.

Numbers (`rules.json`): station = PITT, longest_hold = 8, minutes_between_trains = 2, first_gap = 20.

## Real, chosen, made up

- 30% of the trains are 1 to 12 minutes late, made up (fixed seed)
- riders on board are simulated
- every gap at this station stays the same further on

Real: the weekday timetable of January 2024, the riders of 14 November 2024.

## Tables

| File | Rows | Columns | |
| --- | --- | --- | --- |
| `train.csv` | 108 | trip_id, planned_minute, ready_minute, riders_on_board, riders_a_minute_further_on |  |

## Hand in

A CSV file with the header `trip_id,hold_minutes`:

- `trip_id`: the train
- `hold_minutes`: 0 to 8

**Value (smaller is better):** minutes lost by all riders.

`simple.csv` is a legal answer that a careful person finds quickly. Judge yours: `python grade.py metro-17-control-station answer.csv`

## Source and license

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024, under its developer license, https://www.bart.gov/schedules/developers/developer-license-agreement.
- Riders: hourly counts between stations of the San Francisco Bay Area Rapid Transit District, https://www.bart.gov/about/reports/ridership, Creative Commons Attribution License.
- Riders on board are simulated: the agency publishes no loads by train.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.
