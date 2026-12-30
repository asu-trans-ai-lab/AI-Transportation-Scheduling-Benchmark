# 55 trains, four yards, one night

*track x station*

The trains of the evening sleep on the storage tracks that were read from aerial photos. Which train stands on which track, and which departure of the morning does it take?

## Rules

- Every train of `arrival.csv` takes one departure of `departure.csv`: same yard, same number of cars.
- A track is a dead end: of two trains on it, the one that came first cannot leave first. The cars on a track are never more than `cars`.
- A train stands at least `shortest_stay_minutes`.
- A train may stay without a track (leave `track` empty). It then counts like 100 tracks and has no shortest stay.

Numbers (`rules.json`): shortest_stay_minutes = 240, value_of_a_train_without_a_track = 100.

## Real, chosen, made up

- every storage track is open at one end only
- 4 hours of shortest stay
- trains keep their length

Real: the yards, from aerial photos of 2022 and OpenStreetMap, and the trains of a weekday in January 2024.

## Tables

| File | Rows | Columns | |
| --- | --- | --- | --- |
| `arrival.csv` | 55 | arrival_id, yard, minute, line, cars | minute: 1440 = midnight, later is after midnight |
| `departure.csv` | 55 | departure_id, yard, minute, line, cars | minute after midnight of the next morning |
| `track.csv` | 66 | yard, track, cars, clear_m | track: number of the track; clear_m: length that can be used |

## Hand in

A CSV file with the header `arrival_id,track,departure_id`:

- `arrival_id`: the train of the evening
- `track`: its track, or empty
- `departure_id`: its departure in the morning

**Value (smaller is better):** tracks used + 100 for each train without a track.

`simple.csv` is a legal answer that a careful person finds quickly. Judge yours: `python grade.py metro-09-track-yard answer.csv`

## Source and license

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024, under its developer license, https://www.bart.gov/schedules/developers/developer-license-agreement.
- `track.csv`: read from aerial photos of the USGS National Map (public domain) and from OpenStreetMap, (c) OpenStreetMap contributors. This table is under the Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.
