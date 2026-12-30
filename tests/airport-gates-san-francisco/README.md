# How few gates? United at San Francisco, 1 day

United lands 130 times and leaves 130 times at San Francisco on Thursday 4 January 2024 (its own domestic flights). The flights come in waves, and the late evening wave sets the number of gates. Each flight may move by a few minutes. How few gates are enough?

## Rules

- Every row of `stay.csv` takes 1 gate. A stay with both flights holds the gate from landing to departure.
- A stay with only a landing holds the gate for `minutes_at_gate_after_landing`; then the plane is towed away. A stay with only a departure holds it for `minutes_at_gate_before_departure`.
- Between 2 planes at a gate there are at least `minutes_between_planes` minutes.
- A landing and a departure may each move by at most `most_shift` minutes, in whole minutes. A turn stays at least `shortest_turn` minutes long, or as long as in the timetable if it is shorter there.

The numbers are in `rules.json`. Times are minutes after midnight, local time.

## Answer

A CSV file with the columns `stay,gate,arrival_shift,departure_shift`, 1 row for each stay. The name of a gate is free. A flight that a stay does not have gets shift 0.

The value is 1000 x gates + minutes moved. Smaller is better. `python grade.py answer.csv` checks every rule and prints the value.

`simple.csv` is a legal answer: no flight moves, and each plane takes the first free gate. It needs 31 gates, value 31000. A better answer exists.

## Files

| File | Holds |
| --- | --- |
| `stay.csv` | 180 stays: plane, landing, departure, scheduled times |
| `rules.json` | The numbers of the rules |
| `simple.csv` | The simple answer |
| `grade.py` | The judge, Python only |
| `flight.csv` | The 260 flights with scheduled and actual times; not needed for the answer |
| `index.html` | A web page that shows the test, draws an answer gate by gate and grades it in the browser; it needs no other file |
| `LICENSE.txt` | The license |

## What is real

The flights, planes and scheduled times: Airline On-Time Statistics, Bureau of Transportation Statistics, United States Department of Transportation, https://www.transtats.bts.gov/ontime/. They were copied from its web pages on 30 December 2026 and checked against its monthly file: all 260 flights agree.

## What is chosen

- All numbers in `rules.json`.
- A landing is paired with the next departure of the same plane that day. A plane on the ground for over 180 minutes is towed away: it makes 2 stays.
- Every plane fits every gate. In truth, wide planes need larger gates.
- Regional partners and international flights use gates too, and are not here. So the answer is not the number of gates that United has or needs.
- Plane N37277 has 11 minutes between its scheduled landing and its scheduled departure. It was probably put on that flight on the day.

This is a test for planning methods, not a study of United or of the airport. Neither they nor the Bureau took part in it.

## License

CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. Please give credit to the Transportation+AI Lab, Arizona State University. The license claims no right in the flight records themselves.
