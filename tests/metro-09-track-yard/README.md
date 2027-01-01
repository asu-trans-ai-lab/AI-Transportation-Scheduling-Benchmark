# 55 trains, four yards, one night

*Number 40010-T09-4-01. Metro, tracks, station; San Francisco Bay Area. Kind of model: assignment. S2 cells: Concord Yard `808560dc`, Daly City Yard `808f7c0c`, Hayward Yard `808f95ac`, Richmond Yard `80859d54`*

The trains of the evening sleep on the storage tracks that were read from aerial photos. Which train stands on which track, and which departure of the morning does it take?

## Rules

- Every train of `arrival.csv` takes one departure of `departure.csv`: same yard, same number of cars.
- A track is a dead end: of two trains on it, the one that came first cannot leave first. The cars on a track are never more than `cars`.
- A train stands at least `shortest_stay_minutes`.
- A train may stay without a track (leave `track` empty). It then counts like `value_of_a_train_without_a_track` tracks and has no shortest stay.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `shortest_stay_minutes` | 240 | minutes | a train stands at least this long |
| `value_of_a_train_without_a_track` | 100 | tracks | what a train without a track counts |

## Tables

**`arrival.csv`**, 55 rows: the trains of the evening

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `arrival_id` | text |  | the train |
| `yard` | text |  | its yard |
| `minute` | whole number | minutes after midnight | when it comes; 1440 = midnight, later is after midnight |
| `line` | text |  | its line |
| `cars` | whole number | cars | its length |

**`departure.csv`**, 55 rows: the departures of the next morning

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `departure_id` | text |  | the departure |
| `yard` | text |  | its yard |
| `minute` | whole number | minutes after midnight of the next morning | when it leaves |
| `line` | text |  | its line |
| `cars` | whole number | cars | its length |

**`track.csv`**, 66 rows: the storage tracks

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `yard` | text |  | its yard |
| `track` | whole number |  | number of the track |
| `cars` | whole number | cars | cars that fit |
| `clear_m` | whole number | meters | length that can be used |

## Hand in

A CSV file with the header `arrival_id,track,departure_id`, one row for each of the 55 trains:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `arrival_id` | text |  | the train of the evening |
| `track` | whole number, may be empty |  | its track, or empty |
| `departure_id` | text |  | its departure in the morning |

**Value (smaller is better):** tracks used + 100 for each train without a track.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 946.

```bash
python grade.py metro-09-track-yard answer.csv
```

For a solver: `python models/write.py metro-09-track-yard` writes this test as a model file (MPS), `python models/gams_source.py metro-09-track-yard` as complete GAMS source.

## What is real, what is not

- Real: the yards, from aerial photos of 2022 and OpenStreetMap, and the trains of a weekday in January 2024.
- Chosen or made up: every storage track is open at one end only.
- Chosen or made up: 4 hours of shortest stay.
- Chosen or made up: trains keep their length.

## Sources and terms

- Trains and times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024. Terms: developer license of the agency, https://www.bart.gov/schedules/developers/developer-license-agreement.
- `track.csv` and the positions of the yards: read from aerial photos of the USGS National Map (public domain) and from OpenStreetMap, (c) OpenStreetMap contributors. Terms: Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/.

## Papers on this question

- Freling, Lentink, Kroon, Huisman (2005), Shunting of passenger train units in a railway station, Transportation Science, [10.1287/trsc.1030.0076](https://doi.org/10.1287/trsc.1030.0076)

## A picture

[The best stored plan as a picture](../../pictures/metro-09-track-yard.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
