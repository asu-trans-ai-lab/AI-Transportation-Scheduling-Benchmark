# Vans that bring riders to the train

*vehicle x station*

Riders around Dublin/Pleasanton want to reach a certain train in the morning. Which van picks up whom, in which order?

## Rules

- A van starts at the station, picks up at most `places` riders of one train and brings them back.
- From the first pick-up to the station it takes `longest_ride_min` at most: `stop_min` at every rider plus the driving times.
- A tour takes the way to the first rider + the ride + `tour_min`.

Numbers (`rules.json`): places = 6, longest_ride_min = 18, stop_min = 1, tour_min = 5, station = DUBL.

## Real, chosen, made up

- the riders and their homes are made up

Real: the street network of the San Francisco Bay Area.

## Tables

| File | Rows | Columns | |
| --- | --- | --- | --- |
| `minutes.csv` | 3,996 | train, from_rider, to_rider, minutes | 0 is the station; minutes to drive |

## Hand in

A CSV file with the header `train,tour,position,rider`:

- `train`: the train they want
- `tour`: number of the tour, new for every train
- `position`: 1, 2, 3 ...
- `rider`: number of the rider

**Value (smaller is better):** minutes of all vans.

`simple.csv` is a legal answer that a careful person finds quickly. Judge yours: `python grade.py metro-13-vehicle-station answer.csv`

## Source and license

- `minutes.csv`: worked out on the Bay Area street network of GMNS Plus (Apache 2.0), https://github.com/HanZhengIntelliTransport/GMNS_Plus_Dataset, which is made from OpenStreetMap, (c) OpenStreetMap contributors. This table is under the Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.
