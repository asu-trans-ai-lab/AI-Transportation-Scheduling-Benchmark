# How few gates? American at Chicago O'Hare, 1 day

*Number 4100013-A09-4-01. Air, tracks, station; Chicago O'Hare airport. Kind of model: intervals. S2 cells: Chicago O'Hare airport `880fb424`*

American lands 153 times and leaves 153 times at Chicago O'Hare on Wednesday 12 June 2024 (its own domestic flights). Each flight may move by a few minutes. How few gates are enough?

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

**`stay.csv`**, 201 rows: 201 stays: plane, landing, departure, scheduled times

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `stay` | text |  | the stay |
| `plane` | text |  | tail number |
| `landing` | text, may be empty |  | flight that lands |
| `departure` | text, may be empty |  | flight that leaves |
| `arrival_minute` | whole number, may be empty | minutes after midnight | scheduled landing |
| `departure_minute` | whole number, may be empty | minutes after midnight | scheduled departure |

## Hand in

A CSV file with the header `stay,gate,arrival_shift,departure_shift`, one row for each of the 201 stays; the name of a gate is free:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `stay` | text |  | the stay |
| `gate` | text |  | its gate |
| `arrival_shift` | whole number | minutes | minutes the landing moves, 0 if there is none |
| `departure_shift` | whole number | minutes | minutes the departure moves, 0 if there is none |

**Value (smaller is better):** 1000 for a gate, 1 for a minute moved.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 29,000.

```bash
python grade.py airport-gates-chicago-american answer.csv
```

For a solver: `python models/write.py airport-gates-chicago-american` writes this test as a model file (MPS), `python models/gams_source.py airport-gates-chicago-american` as complete GAMS source.

## What is real, what is not

- Real: the flights, planes and scheduled times of the monthly file of the Bureau; cancelled flights are left out.
- Chosen or made up: all numbers of the rules.
- Chosen or made up: A landing is paired with the next departure of the same plane that day. A plane on the ground for over 180 minutes is towed away: it makes 2 stays (14 times here).
- Chosen or made up: Every plane fits every gate. In truth, wide planes need larger gates.
- Chosen or made up: Regional partners, international flights and other airlines use gates too, and are not here. So the answer is not the number of gates that American has or needs.

## Sources and terms

- Airline On-Time Statistics, Bureau of Transportation Statistics, United States Department of Transportation. Terms: public records of a federal agency; the license here claims no right in them, https://www.transtats.bts.gov/ontime/.

## Papers on this question

- Bouras, Ghaleb, Suryahatmaja, Salem (2014), The airport gate assignment problem: a survey, The Scientific World Journal, [10.1155/2014/923859](https://doi.org/10.1155/2014/923859)

## A picture

[The best stored plan as a picture](../../pictures/airport-gates-chicago-american.png). It shows an answer, so look at it after your own try.

This is a test of planning methods, not a study of American or of the airport. Neither they nor the Bureau took part in it. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
