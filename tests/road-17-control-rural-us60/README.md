# A traffic light as a path through phases and time

*Number 4032111-C17-4-02. Road, control, crossing; Tempe, Arizona. Kind of model: path. S2 cells: Rural Road at US 60 westbound `872b089c`*

Rural Road crosses the ramps of the US 60 freeway in Tempe. Three groups of cars want green: those from the ramp, those on Rural Road in both directions, and those northbound who turn left onto the freeway. In three minutes 231 cars come. Which phase is green when, so that all cars together wait as little as possible?

## Rules

- Time runs in steps of `step_seconds`. The plan is a list of greens from second 0 to `last_second`. Any phase may be the first, and any phase may follow any other.
- From one phase to the next it takes `clearance_seconds` of `change.csv` (yellow and all red). Then the new phase is green for at least `shortest_green_seconds`; `from_phase` 0 is the start. Both are rounded up to whole steps. Only the last green may be shorter.
- A lane group has green in the phases listed in `lane_group.csv`. If it has green in both phases, it keeps its green during the change.
- Cars come evenly: a lane group with n = `cars_an_hour` x `minutes_of_arrivals` / 60 cars (to the nearest whole number) gets car j at second (j - 1/2) x 60 x `minutes_of_arrivals` / n, rounded down to a step.
- In each step every lane with green lets one car go, first come, first served. A car may go in the step in which it comes. Nobody goes in any other step.
- All cars are gone at `last_second`.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `step_seconds` | 2 | seconds | length of a step; also the time between two cars of a lane |
| `minutes_of_arrivals` | 3 | minutes | cars come during this time |
| `last_second` | 240 | seconds | end of the plan |

## Tables

**`phase.csv`**, 3 rows: the phases: which lane groups have green together

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `phase` | whole number |  | number of the phase |
| `serves` | text |  | who has green |

**`lane_group.csv`**, 7 rows: the lanes at the stop lines; lanes with the same turn and the same green stand together

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `group_id` | text |  | the lane group |
| `street` | text |  | where the cars come from |
| `heading` | text |  | where they drive to |
| `turn` | text |  | left, through, right |
| `lanes` | whole number | lanes | lanes |
| `cars_an_hour` | whole number | cars an hour | cars that come in one hour |
| `phases` | text |  | the phases with green for this lane group |

**`change.csv`**, 9 rows: what a change of phase takes

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `from_phase` | whole number |  | the phase that ends; 0: the start of the plan |
| `to_phase` | whole number |  | the phase that begins |
| `clearance_seconds` | whole number | seconds | yellow and all red in between |
| `shortest_green_seconds` | whole number | seconds | shortest green of the new phase; it includes the time that people need to walk across |

## Hand in

A CSV file with the header `phase,green_from,green_until`, one row for each green, in the order of time:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `phase` | whole number |  | the phase that is green |
| `green_from` | whole number | seconds | first second |
| `green_until` | whole number | seconds | the green ends here |

**Value (smaller is better):** seconds that all cars wait at the stop lines.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 6,960.

```bash
python grade.py road-17-control-rural-us60 answer.csv
```

For a solver: `python models/write.py road-17-control-rural-us60` writes this test as a model file (MPS), `python models/gams_source.py road-17-control-rural-us60` as complete GAMS source.

`index.html` is a web page that draws the test and grades an answer in the browser. Download the folder and open it.

## What is real, what is not

- Real: the crossing, its lanes, the cars an hour, the phases, the shortest greens and the clearances.
- Chosen or made up: cars come evenly; on the street they come in groups.
- Chosen or made up: one car a lane every 2 seconds.
- Chosen or made up: a left turn goes only in a phase of its own; no right turn on red.
- Chosen or made up: any phase may follow any other, as in the paper of Li, Mirchandani and Zhou (2015).

## Sources and terms

- Lanes, cars an hour, shortest greens, yellow and all red, and the morning plan: the signal file of Tempe, Arizona, an example of the open tool utdf2gmns (Luo, Zhang and Zhou). Terms: MIT License, https://github.com/xyluo25/utdf2gmns.

## Papers on this question

- Li, Mirchandani, Zhou (2015), Solving simultaneous route guidance and traffic signal optimization problem using space-phase-time hypernetwork, Transportation Research Part B, [10.1016/j.trb.2015.08.011](https://doi.org/10.1016/j.trb.2015.08.011)
- Sen, Head (1997), Controlled optimization of phases at an intersection, Transportation Science, [10.1287/trsc.31.1.5](https://doi.org/10.1287/trsc.31.1.5)
- Lin, Wang (2004), An enhanced 0-1 mixed-integer LP formulation for traffic signal control, IEEE Transactions on Intelligent Transportation Systems, [10.1109/tits.2004.838217](https://doi.org/10.1109/tits.2004.838217)
- Lo (2001), A cell-based traffic control formulation, Transportation Science, [10.1287/trsc.35.2.148.10136](https://doi.org/10.1287/trsc.35.2.148.10136)
- Varaiya (2013), Max pressure control of a network of signalized intersections, Transportation Research Part C, [10.1016/j.trc.2013.08.014](https://doi.org/10.1016/j.trc.2013.08.014)

## A picture

[The best stored plan as a picture](../../pictures/road-17-control-rural-us60.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not advice to a city. The City of Tempe took no part in it and does not endorse it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
