# One queue on 99 days

*Number 4001002-T01-0-01. Metro, riders, station; San Francisco Bay Area. Kind of model: queue. S2 cells: Antioch `808557a4`, Pittsburg Center `80855be4`, Pittsburg / Bay Point `80855c4c`, North Concord / Martinez `8085670c` and 6 more in `test.json`*

Riders of the Antioch branch come to one platform. Trains come every 10 minutes. On each of 99 days: how many riders are left behind at worst, when is the platform empty again, and how long do all riders wait together?

## Rules

- Riders come evenly within each hour; the first hour starts at 5:00 (minute 300).
- A train takes `places` riders at most, first come, first served. The first train leaves at `first_train_minute`, then one every `every_minutes`, until nobody waits.
- Minutes count from midnight.
- A number counts as right within the tolerance: `tolerance_riders` for the riders left behind, `tolerance_waiting_percent` for the waiting. The minute must be exact.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `places` | 1,150 | riders | places in a train |
| `every_minutes` | 10 | minutes | time between two trains |
| `first_train_minute` | 310 | minutes after midnight | the first train leaves |
| `tolerance_riders` | 1 | riders | most_left_behind may be off by this much |
| `tolerance_waiting_percent` | 0.1 | % | waiting_rider_minutes may be off by this much |

## Tables

**`riders_by_hour.csv`**, 1,881 rows: riders who come to the platform, by day and hour

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `date` | text |  | the day |
| `hour` | whole number | 5 to 23 | the hour that starts then |
| `riders` | whole number | riders | riders who come in this hour |

## Hand in

A CSV file with the header `date,most_left_behind,last_minute_with_riders_left,waiting_rider_minutes`, one row for each of the 99 days:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `date` | text |  | the day |
| `most_left_behind` | number | riders | most riders still on the platform right after a train has left |
| `last_minute_with_riders_left` | whole number | minutes after midnight | minute of the last train that left riders behind, 0 if there was none |
| `waiting_rider_minutes` | number | rider-minutes | waiting of all riders together |

**Value (smaller is better):** share of the 297 numbers that are wrong, in %.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 58.585859.

```bash
python grade.py metro-01-riders-station answer.csv
```

## What is real, what is not

- Real: the riders by hour, 62 days of 2019 and 37 of 2020.
- Chosen or made up: one place for the whole branch, 1,150 places in a train, a train every 10 minutes.

## Sources and terms

- Riders: hourly counts between stations of the San Francisco Bay Area Rapid Transit District. Terms: Creative Commons Attribution License, https://www.bart.gov/about/reports/ridership.

## Papers on this question

- Ceder (1984), Bus frequency determination using passenger count data, Transportation Research Part A, [10.1016/0191-2607(84)90019-0](https://doi.org/10.1016/0191-2607%2884%2990019-0)

## A picture

[The best stored plan as a picture](../../pictures/metro-01-riders-station.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
