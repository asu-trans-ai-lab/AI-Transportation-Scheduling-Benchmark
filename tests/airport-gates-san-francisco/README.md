# How few gates? United at San Francisco, 1 day

*Number 4001013-A09-4-01. Air, tracks, station; San Francisco International Airport. Kind of model: intervals. S2 cells: San Francisco International Airport `808f77ec`*

United lands 130 times and leaves 130 times at San Francisco on Thursday 4 January 2024 (its own domestic flights). The flights come in waves, and the late evening wave sets the number of gates. Each flight may move by a few minutes. How few gates are enough?

## Rules

- Every row of `stay.csv` takes 1 gate. A stay with both flights holds the gate from landing to departure.
- A stay with only a landing holds the gate for `minutes_at_gate_after_landing`; then the plane is towed away. A stay with only a departure holds it for `minutes_at_gate_before_departure`.
- Between 2 planes at a gate there are at least `minutes_between_planes` minutes.
- A landing and a departure may each move by at most `most_shift` minutes, in whole minutes. A turn stays at least `shortest_turn` minutes long, or as long as in the timetable if it is shorter there.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `most_shift` | 5 | minutes | a flight may move by this much, earlier or later |
| `shortest_turn` | 45 | minutes | shortest time from landing to departure |
| `minutes_at_gate_after_landing` | 45 | minutes | a plane that is towed away holds the gate this long |
| `minutes_at_gate_before_departure` | 60 | minutes | a plane that is towed in holds the gate this long |
| `minutes_between_planes` | 15 | minutes | between two planes at one gate |
| `cost_of_a_gate` | 1,000 | minutes moved | what a gate counts |

## Tables

**`stay.csv`**, 180 rows: 180 stays: plane, landing, departure, scheduled times

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `stay` | text |  | the stay |
| `plane` | text |  | tail number |
| `landing` | text, may be empty |  | flight that lands |
| `departure` | text, may be empty |  | flight that leaves |
| `arrival_minute` | whole number, may be empty | minutes after midnight | scheduled landing |
| `departure_minute` | whole number, may be empty | minutes after midnight | scheduled departure |

**`flight.csv`**, 260 rows: the 260 flights with scheduled and actual times; not needed for the answer

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `kind` | text |  | lands or leaves |
| `flight` | text |  | flight number |
| `plane` | text |  | tail number |
| `other_airport` | text |  | where it comes from or goes to |
| `scheduled_minute` | whole number | minutes after midnight | in the timetable |
| `actual_minute` | whole number, may be empty | minutes after midnight | on the day |

## Hand in

A CSV file with the header `stay,gate,arrival_shift,departure_shift`, one row for each of the 180 stays; the name of a gate is free:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `stay` | text |  | the stay |
| `gate` | text |  | its gate |
| `arrival_shift` | whole number | minutes | minutes the landing moves, 0 if there is none |
| `departure_shift` | whole number | minutes | minutes the departure moves, 0 if there is none |

**Value (smaller is better):** 1000 for a gate, 1 for a minute moved.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 31,000.

```bash
python grade.py airport-gates-san-francisco answer.csv
```

For a solver: `python models/write.py airport-gates-san-francisco` writes this test as a model file (MPS), `python models/gams_source.py airport-gates-san-francisco` as complete GAMS source.

## What is real, what is not

- Real: the flights, planes and scheduled times. They were copied from the web pages of the Bureau on 30 December 2026 and checked against its monthly file: all 260 flights agree.
- Chosen or made up: all numbers of the rules.
- Chosen or made up: A landing is paired with the next departure of the same plane that day. A plane on the ground for over 180 minutes is towed away: it makes 2 stays.
- Chosen or made up: Every plane fits every gate. In truth, wide planes need larger gates.
- Chosen or made up: Regional partners and international flights use gates too, and are not here. So the answer is not the number of gates that United has or needs.
- Chosen or made up: Plane N37277 has 11 minutes between its scheduled landing and its scheduled departure. It was probably put on that flight on the day.
- Chosen or made up: An actual time after midnight is written as a small minute: 20 is twenty past midnight of the next day.

## Sources and terms

- Airline On-Time Statistics, Bureau of Transportation Statistics, United States Department of Transportation. Terms: public records of a federal agency; the license here claims no right in them, https://www.transtats.bts.gov/ontime/.

## Papers on this question

- Bouras, Ghaleb, Suryahatmaja, Salem (2014), The airport gate assignment problem: a survey, The Scientific World Journal, [10.1155/2014/923859](https://doi.org/10.1155/2014/923859)

## A picture

[The best stored plan as a picture](../../pictures/airport-gates-san-francisco.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not a study of United or of the airport. Neither they nor the Bureau took part in it. `index.html` is a web page that shows the test, draws an answer gate by gate and grades it in the browser; it needs no other file. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
