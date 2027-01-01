# For people who run trains, buses, vans, yards, gates and lights

A test here is a real place, one question and exact rules. It tells you three things: what a plan costs, whether it keeps every rule, and how far it can be from the best. The last one needs a lower bound, and every test here has one or asks for one.

## What a better plan changes

*Simple plan*: a plan that a careful person makes quickly. It is ours, **not what the agency does**. So the difference shows what planning can be worth under these rules. It is no promise of savings.

| You run | Question | Simple plan | Best plan | Can it get better? |
| --- | --- | --- | --- | --- |
| buses, [Phoenix area](tests/bus-15-vehicle-phoenix) | how few buses for 7,440 trips | 751 buses, no empty runs | 587 buses, 4,462 empty minutes | no, proven |
| gates, [San Francisco airport](tests/airport-gates-san-francisco) | how few gates for 180 stays | 31 gates | 29 gates, 19 minutes moved in all | no, proven |
| vans, [Dublin/Pleasanton station](tests/metro-13-vehicle-station) | who picks up 108 riders | 108 trips, 2,323 van minutes | 34 tours, 1,023 van minutes | no, proven |
| yards, [Bay Area metro](tests/metro-09-track-yard) | where 55 trains sleep | 46 tracks, 9 trains without one | 30 tracks, 1 train without one | no, two solvers say so |
| drivers, [Bay Area metro](tests/metro-23-driver-network) | how few drivers for 645 runs, if nobody works longer than 10 hours | 124 drivers | 116 | no, proven |
| a crowded line, [Bay Area metro](tests/metro-06-time-line) | when 19 trains leave, so that 76,501 riders wait least | 224 runs, 24.7 minutes a rider | 192 runs, 13.8 minutes a rider | no, one program says so |
| train crews, [Boston commuter rail](tests/rail-23-crew-boston) | how few crews for 558 trains, if all are home in time | 129 crews | 98 | no, proven |
| train control, [Pittsburg/Bay Point station](tests/metro-17-control-station) | how long to hold 108 trains | 83,624 minutes lost by riders | 79,431 minutes, 43 trains held | no, proven |
| a tunnel, [under the San Francisco Bay](tests/metro-05-time-station) | which of 259 trains goes first | 142,351 rider minutes late | 139,732 | no, proven |
| freight cars, [23 yards](tests/freight-03-blocks-ras2026) | which blocks to build for 48 groups | 28 groups left behind | 4 left behind, 42 blocks | no, two solvers say so |
| freight cars, [41 yards](tests/freight-03-blocks-ras2026-large) | the same for 233 groups | 153 groups left behind | 5 left behind, 150 blocks | no, two solvers say so |
| a freight line, [Belen to Clovis](tests/freight-06-time-clovis) | which of 32 trains waits at which passing place | 761 minutes of waiting | 375 | no, one program says so |
| a freight line, [Oklahoma](tests/freight-06-time-waynoka) | the same | 846 | 240 | no, one program says so |
| a freight line, [Appalachia](tests/freight-06-time-bluefield) | the same for 24 trains | 428 | 285 | no, one program says so |
| a small light, [Rural at US 60](tests/road-17-control-rural-us60) | which light is green, and how long | 30.1 seconds a car | 25.4 | no, proven |
| a light, [Mill at US 60](tests/road-17-control-mill-us60) | the same | 59.1 seconds a car | 43.8 | no, one program says so |
| a large light, [Rural at Southern](tests/road-17-control-rural-southern) | the same | 46.3 seconds a car | 37.8 | not known; no plan is below 20.2 |

**What a rest at home is worth.** For the 558 trains of Boston: 98 crews if a day with four hours of rest at home may last 16 hours, 104 if it may last 14, and 115 without such days. All three are proven.

**What an hour more is worth.** The same 645 runs, fewest drivers for the longest day that you allow: 148 at 8 hours, 133 at 9, 116 at 10, 115 at 11, 113 at 12. All five are proven. From 9 to 10 hours the hour saves 17 drivers, from 10 to 11 only one. `python grade.py copy metro-23-driver-network nine-hours longest_day=540` makes the test for your own rule.

**Not a day of a person.** [The older drivers test](tests/metro-21-driver-station) asks only how many runs need a fresh driver: 58. It has no longest day, and in its best plan some drivers would work 21 hours. It is a matching for students, not a plan for people.

**How it stands a bad day.** `python grade.py late TEST answer.csv` lets trains and buses come late and counts what breaks. The plan with the fewest buses has the least slack: with three trips in ten up to 12 minutes late, 742 trips a day start late, against 463 in the simple plan with 164 more buses. At the gates it is the other way round: on the real day the best plan found a gate still taken 3 times, the simple one 11 times.

## Your own city

If you have a timetable in GTFS form, one line is enough:

```bash
python grade.py city my_feed.zip my-city                      # any agency, any day: how few vehicles?
python grade.py city my_feed.zip my-city day=2024-01-10 kind=bus rest=5 speed=25 longest_empty=20
```

For a railway there are two more: `python grade.py crews my_feed.zip my-railway` (fewest crews, everybody home in time) and `python grade.py week my_feed.zip` (fewest train sets, week after week).

It finds the terminals, writes the tables, a page and a model file, and, with `pip install highspy`, solves the test. For the other questions, copy a test and put in your tables: `python grade.py copy metro-05-time-station my-tunnel`, then `python grade.py build`.

**See a plan happen.** `python grade.py replay TEST answer.csv` writes one line for every event: time, who, where, what. A dispatcher can read it, and a simulator or a map can play it.

**Check a plan that you bought.** Put the plan of your software or your consultant into the answer table. The judge says which rule it breaks, what it costs, and how much a better plan could still save at most.

## What it does not tell you

- **One question at a time.** Buses without drivers, yards without the next morning's timetable. In practice one decides about the other; no test joins two of them yet.
- **Whole rules of a union agreement.** The drivers test knows breaks and a longest day, but no meals, split days, overtime or pay.
- **One day, mostly without surprises.** Delays, breakdowns and sick drivers are not in it. The van and light tests know all riders and cars beforehand; a dispatcher does not.
- **Rules that you know and we do not.** Union rules, garages, chargers, contracts, who may use which bus. The part "What is real, what is not" on each page says what was left out.
- **It is not advice**, and none of the agencies named here took part.

Does a rule make a test useless for you? That is the most useful thing you can tell us: [open an issue](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=3-comment.yml).
