# One queue on 99 days

*riders x station*

Riders of the Antioch branch come to one platform. Trains come every 10 minutes. On each of 99 days: how many riders are left behind at worst, when is the platform empty again, and how long do all riders wait together?

## Rules

- Riders come evenly within each hour; the first hour starts at 5:00 (minute 300).
- A train takes `places` riders at most, first come, first served. The first train leaves at `first_train_minute`, then one every `every_minutes`, until nobody waits.
- Minutes count from midnight.

Numbers (`rules.json`): places = 1150, every_minutes = 10, first_train_minute = 310.

## Real, chosen, made up

- one place for the whole branch, 1,150 places in a train, a train every 10 minutes

Real: the riders by hour, 62 days of 2019 and 37 of 2020.

## Tables

| File | Rows | Columns | |
| --- | --- | --- | --- |
| `riders_by_hour.csv` | 1,881 | date, hour, riders |  |

## Hand in

A CSV file with the header `date,most_left_behind,last_minute_with_riders_left,waiting_rider_minutes`:

- `date`: the day
- `most_left_behind`: most riders still on the platform right after a train has left (1 rider of tolerance)
- `last_minute_with_riders_left`: minute of the last train that left riders behind, 0 if there was none
- `waiting_rider_minutes`: waiting of all riders together (0.1% of tolerance)

**Value (smaller is better):** share of the 297 numbers that are wrong, in %.

`simple.csv` is a legal answer that a careful person finds quickly. Judge yours: `python grade.py metro-01-riders-station answer.csv`

## Source and license

- Riders: hourly counts between stations of the San Francisco Bay Area Rapid Transit District, https://www.bart.gov/about/reports/ridership, Creative Commons Attribution License.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.
