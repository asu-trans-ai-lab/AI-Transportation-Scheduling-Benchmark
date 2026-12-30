# A new driver, or one who has rested

*driver x station*

At every terminal a driver gets off a train, rests, and takes another one. Which driver takes which of the 645 runs, so that as few drivers as possible start fresh?

## Rules

- A driver who arrives with one run can take one later run from the same station after `shortest_break` minutes.

Numbers (`rules.json`): shortest_break = 10.

## Real, chosen, made up

- only the break counts here

Real: the weekday timetable of January 2024, the break of the labor agreement.

## Tables

| File | Rows | Columns | |
| --- | --- | --- | --- |
| `run.csv` | 645 | trip_id, line, origin, destination, departure_min, arrival_min |  |

## Hand in

A CSV file with the header `arrival_trip,departure_trip`:

- `arrival_trip`: the run that ends
- `departure_trip`: the next run of the same driver

**Value (smaller is better):** runs that need a new driver.

`simple.csv` is a legal answer that a careful person finds quickly. Judge yours: `python grade.py metro-21-driver-station answer.csv`

## Source and license

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024, under its developer license, https://www.bart.gov/schedules/developers/developer-license-agreement.
- Break of a driver: from the public labor agreement of the San Francisco Bay Area Rapid Transit District and ATU Local 1555.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.
