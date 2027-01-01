# 88 trains on one line, Belen, New Mexico to Clovis, New Mexico

*Number 4032-F06-6-01. Freight rail, timetable, line; Eastern New Mexico. Kind of model: path. S2 cells: Belen `8721f0d4`, passing place at mile 20 `871f5fa4`, passing place at mile 40 `871f410c`, passing place at mile 65 `871f2694` and 9 more in `test.json`*

88 trains a day use a line of 237 miles between Belen, New Mexico and Clovis, New Mexico, 44 of them out and 44 back. Most of it has two tracks, but 4 short blocks have only one, and a train can wait only before it starts or at a passing place, about every 20 miles. When two trains meet, one of them has to stand there. Which one, and where, so that all trains together wait as little as possible?

## Rules

- Every train runs over the whole line, `out` from block 1 to the last one, `back` the other way round. It does not start before its `ready_minute`, and each block takes the `minutes` of its speed.
- A train waits only before it starts or at a place where `trains_can_wait` is 1. There it stands clear of the line, and any number of trains can stand there.
- A block holds as many trains as it has tracks, in both directions together. A train holds it from the minute it enters until `minutes_behind` minutes after it has left.
- No train waits more than `most_wait` minutes in all. Minutes are whole.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `minutes_behind` | 2 | minutes | a block stays taken so long after a train has left it |
| `most_wait` | 600 | minutes | longest wait of a train, all its stops together |

## Tables

**`train.csv`**, 88 rows: the trains

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `train` | text |  | the train |
| `direction` | text |  | `out`: from block 1 on, `back`: from the last block on |
| `speed` | text |  | fast, normal or slow |
| `ready_minute` | whole number | minutes after midnight | it can start then |

**`block.csv`**, 25 rows: the blocks of the line, in order

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `block` | whole number |  | number of the block |
| `from_place` | whole number |  | place at its beginning |
| `to_place` | whole number |  | place at its end |
| `miles` | number | miles | its length |
| `miles_an_hour` | number | miles an hour | speed of a normal train |
| `tracks` | whole number |  | trains that it holds at the same time |

**`place.csv`**, 26 rows: the places between the blocks

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `place` | whole number |  | number of the place |
| `mile` | number | miles | miles from the beginning of the line |
| `trains_can_wait` | whole number |  | 1: a train can wait here |

**`minutes.csv`**, 75 rows: running times

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `block` | whole number |  | the block |
| `speed` | text |  | fast, normal or slow |
| `minutes` | whole number | minutes | time for the block, rounded up |

## Hand in

A CSV file with the header `train,block,minute`, one row for each train on each block:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `train` | text |  | the train |
| `block` | whole number |  | the block |
| `minute` | whole number | minutes after midnight | it enters the block in this minute |

**Value (smaller is better):** minutes that all trains wait.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 17,461.

```bash
python grade.py freight-06-time-clovis-day answer.csv
```

For a solver: `python models/write.py freight-06-time-clovis-day` writes this test as a model file (MPS), `python models/gams_source.py freight-06-time-clovis-day` as complete GAMS source.

## What is real, what is not

- Real: the line: its length, its speeds and where it has one track, from the open network of the RAS 2026 competition.
- Chosen or made up: the trains: their number, speeds and starting times are made up, one after the other in both directions; this is not the traffic of any railroad.
- Chosen or made up: trains have no length, and starting and stopping take no time.
- Chosen or made up: passing places about every 20 miles, with room for any number of trains; the real ones are not known to us.
- Chosen or made up: blocks are pieces of line between two changes of the track, not signal blocks.
- Chosen or made up: 2 minutes behind a train, and at most 600 minutes of waiting for each train.

## Sources and terms

- The line: INFORMS RAS 2026 Problem Solving Competition, rail network (Peiheng Li and Xuesong Zhou), made in part from OpenStreetMap, (c) OpenStreetMap contributors. `block.csv` and `place.csv` are under the Open Database License 1.0. Terms: for research, education and the testing of algorithms; parts from OpenStreetMap: Open Database License 1.0, https://github.com/asu-trans-ai-lab/RAS2026-PSC.
- The trains, the passing places and the best plan: timetabling work of the Transportation+AI Lab, Arizona State University. Terms: CC BY 4.0.

## Papers on this question

- Zhou, Zhong (2007), Single-track train timetabling with guaranteed optimality: Branch-and-bound algorithms with enhanced lower bounds, Transportation Research Part B, [10.1016/j.trb.2006.05.003](https://doi.org/10.1016/j.trb.2006.05.003)
- Meng, Zhou (2014), Simultaneous train rerouting and rescheduling on an N-track network, Transportation Research Part B, [10.1016/j.trb.2014.05.005](https://doi.org/10.1016/j.trb.2014.05.005)
- Harrod (2012), A tutorial on fundamental model structures for railway timetable optimization, Surveys in Operations Research and Management Science, [10.1016/j.sorms.2012.08.002](https://doi.org/10.1016/j.sorms.2012.08.002)

## A picture

[The best stored plan as a picture](../../pictures/freight-06-time-clovis-day.png). It shows an answer, so look at it after your own try.

The railway network comes from OpenStreetMap. We make no claim that it is accurate or complete. It is for the study of supply chains and planning methods; it is not operating data of any railroad and not for use in operations. This is a test of planning methods. It is not railroad operating data, and no railroad took part in it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
