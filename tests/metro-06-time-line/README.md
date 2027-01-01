# A timetable for a crowded line, both directions, one whole day

*Number 4001002-T06-4-01. Metro, timetable, line; San Francisco Bay Area. Kind of model: path. S2 cells: Antioch `808557a4`, Pittsburg / Bay Point `80855c4c`, Concord `8085672c`, Walnut Creek `80856194` and 2 more in `test.json`*

76,501 riders travel on one branch of a metro on a day in December 2019. In the morning more of them come than the trains can take, so queues build up and trains leave riders behind. 19 trains go back and forth. At which minutes do trains leave from each end, all day, so that riders wait as little as possible and no run is made for nothing?

## Rules

- Riders come minute by minute and board first come, first served. A train of minute t takes riders who came until t, at most `places`. Nobody is left at the end of the day.
- Two trains of a direction leave at least `min_gap` minutes apart. From the first to the last rider of a direction no time without a train is longer than `max_gap` minutes.
- A train needs `minutes_to_other_end` to reach the other end, turning included. It can leave only where a train stands: the trains of the morning, plus arrivals, minus departures. At the same minute arrivals come first.
- Minutes are whole and count from midnight on the clock of the train: all stations of one trip share one departure time, so the whole branch is one queue in each direction.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `places` | 920 | riders | places in a train |
| `cost_of_a_run` | 960 | rider-minutes | a run counts like so many minutes of waiting |
| `min_gap` | 4 | minutes | shortest time between two trains of a direction |
| `max_gap` | 26 | minutes | longest time without a train |
| `last_minute` | 1,448 | minutes after midnight | the day ends here |

## Tables

**`riders.csv`**, 2,232 rows: riders who come, minute by minute

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `direction` | whole number |  | 1: toward San Francisco, 2: toward Antioch |
| `minute` | whole number | minutes after midnight | they come in this minute |
| `riders` | whole number |  | how many |

**`end.csv`**, 2 rows: the two ends of the line

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `direction` | whole number |  | trains of this direction leave here |
| `name` | text |  | its name |
| `minutes_to_other_end` | whole number | minutes | running time and turning |
| `trains_standing_here_in_the_morning` | whole number |  | trains that stand here when the day begins |

## Hand in

A CSV file with the header `direction,minute`, one row for each departure:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `direction` | whole number |  | 1 or 2 |
| `minute` | whole number |  | the train leaves in this minute |

**Value (smaller is better):** minutes that all riders wait, plus 960 for every run.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 2,107,284.

```bash
python grade.py metro-06-time-line answer.csv
```

For a solver: `python models/write.py metro-06-time-line` writes this test as a model file (MPS), `python models/gams_source.py metro-06-time-line` as complete GAMS source.

## What is real, what is not

- Real: the riders by hour of 17 December 2019, the running times of January 2024.
- Chosen or made up: riders are counted by the hour; here they come evenly within it, as whole persons.
- Chosen or made up: 920 places in a train of 8 cars; 19 trains, 16 of them at the outer end in the morning; a run counts like 960 minutes of waiting.
- Chosen or made up: the branch is seen from its busiest point: every rider counts as if he rode through it.
- Chosen or made up: riders do not turn to other ways of travel, and drivers are left out.

## Sources and terms

- Riders: hourly counts between stations of the San Francisco Bay Area Rapid Transit District. Terms: Creative Commons Attribution License, https://www.bart.gov/about/reports/ridership.
- Running times: schedule feed of the San Francisco Bay Area Rapid Transit District, January 2024. Terms: developer license of the agency, https://www.bart.gov/schedules/developers/developer-license-agreement.

## Papers on this question

- Niu, Zhou (2013), Optimizing urban rail timetable under time-dependent demand and oversaturated conditions, Transportation Research Part C, [10.1016/j.trc.2013.08.016](https://doi.org/10.1016/j.trc.2013.08.016)
- Barrena, Canca, Coelho, Laporte (2014), Exact formulations and algorithm for the train timetabling problem with dynamic demand, Computers & Operations Research, [10.1016/j.cor.2013.11.003](https://doi.org/10.1016/j.cor.2013.11.003)
- Murota (2003), Discrete Convex Analysis, SIAM, [10.1137/1.9780898718508](https://doi.org/10.1137/1.9780898718508)

## A picture

[The best stored plan as a picture](../../pictures/metro-06-time-line.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to the agency. The agency took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
