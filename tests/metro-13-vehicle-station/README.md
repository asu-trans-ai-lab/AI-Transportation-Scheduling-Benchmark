# Vans that bring riders to the train

*Number 4001013-T13-4-01. Metro, vehicles, station; San Francisco Bay Area. Kind of model: choose columns. S2 cells: Dublin / Pleasanton `808feeac`*

Riders around Dublin/Pleasanton want to reach a certain train in the morning. Which van picks up whom, in which order?

## Rules

- A van starts at the station, picks up at most `places` riders of one train and brings them back.
- From the first pick-up to the station it takes `longest_ride_min` at most: `stop_min` at every rider plus the driving times.
- A tour takes the way to the first rider + the ride + `tour_min`.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `places` | 6 | riders | places in a van |
| `longest_ride_min` | 18 | minutes | longest ride of the first rider |
| `stop_min` | 1 | minutes | stop at every rider |
| `tour_min` | 5 | minutes | added to every tour |

## Tables

**`minutes.csv`**, 3,996 rows: driving times between the riders of one train; 0 is the station

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `train` | text |  | the train that the riders want |
| `from_rider` | whole number |  | from here; 0 is the station |
| `to_rider` | whole number |  | to here; 0 is the station |
| `minutes` | whole number | minutes | minutes to drive |

## Hand in

A CSV file with the header `train,tour,position,rider`, one row for each of the 108 riders:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `train` | text |  | the train they want |
| `tour` | text |  | number of the tour, new for every train |
| `position` | whole number |  | 1, 2, 3 ... in the order of the pick-ups |
| `rider` | whole number |  | number of the rider |

**Value (smaller is better):** minutes of all vans.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 2,323.

```bash
python grade.py metro-13-vehicle-station answer.csv
```

For a solver: `python models/write.py metro-13-vehicle-station` writes this test as a model file (MPS), `python models/gams_source.py metro-13-vehicle-station` as complete GAMS source.

## What is real, what is not

- Real: the street network of the San Francisco Bay Area.
- Chosen or made up: the riders and their homes are made up.

## Sources and terms

- `minutes.csv`: worked out on the Bay Area street network of GMNS Plus (Apache 2.0), https://github.com/HanZhengIntelliTransport/GMNS_Plus_Dataset, which is made from OpenStreetMap, (c) OpenStreetMap contributors. Terms: Open Database License (ODbL) 1.0, https://opendatacommons.org/licenses/odbl/1-0/.

## Papers on this question

- Cordeau (2006), A branch-and-cut algorithm for the dial-a-ride problem, Operations Research, [10.1287/opre.1060.0283](https://doi.org/10.1287/opre.1060.0283)

## A picture

[The best stored plan as a picture](../../pictures/metro-13-vehicle-station.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
