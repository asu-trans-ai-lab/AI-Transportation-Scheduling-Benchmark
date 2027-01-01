# SchedulingNet

Scheduling questions from real timetables, streets, railways and airports, and a judge that counts every answer again. For new algorithms, solvers, AI models and students.

![Four best plans, drawn from the data here: trains on one line, crews and their day, a traffic light, freight cars through the yards](pictures/banner.png)

**[Goals](#what-we-are-after)** · **[Names](#how-a-test-is-named)** · **[Tests](#the-tests)** · **[One structure](#one-structure-behind-them)** · **[Lower bounds](#how-high-do-the-lower-bounds-reach)** · **[World map](#where-the-data-are)** · **[Try it](#try-it-in-a-minute)** · **[Take part](#take-part)** · **[Guide](GUIDE.md)**

## What we are after

[ImageNet](https://doi.org/10.1109/CVPR.2009.5206848) gave computer vision one shared set of pictures, sorted in a hierarchy of names, and with it one way to compare. Transportation scheduling has good data sets, too, but each has its own form, and most papers compare on their own data. This is a small effort in the same direction. The goal is a long-term one:

1. **One shared set, sorted in a hierarchy.** Real networks, named by place, mode and decision, so that a method made for one city can be tried in another.
2. **Two sides for every question.** A plan, and a lower bound that says how good any plan can be. We give our best effort on both, and what is open stays marked as open.
3. **One ground for all methods.** Solvers, dynamic programming, reinforcement learning and language models hand in under the same rules, and a program checks every answer.

A test is one folder: the question on one page, small tables, and an example that shows the form of an answer. The judge checks every rule, says what happens minute by minute, counts the value, and works out what a lower bound proves. It needs Python and nothing else.

*An open world model for transportation scheduling*: the rules are exact and written by hand, so a learned model can be tested against them.

## How a test is named

![The number 4001013-T05-5-01 taken apart: the place as a square inside a square inside a square, then mode and decision, size, and count](pictures/names.png)

The place follows [Google's S2 squares](https://s2geometry.io): a square is cut into four, each of them into four again. Two numbers that begin alike are near each other, so `find 4001` shows everything around San Francisco and `find 403` everything from Arizona to Oklahoma. The category says who moves (ten modes) and what is decided (six decisions), each at one place, on a line, in a network or in a region. A number is given once and never changes.

```bash
python grade.py find 4001      # everything around San Francisco
python grade.py find F         # everything about freight rail
```

## The tests

Every picture is drawn by a program from the tables of the test and its best stored plan ([tools/pictures.py](tools/pictures.py)). If you want to solve a test yourself, do not look too long.

<!-- gallery: written by grade.py build -->
<table>
<tr>
<td width="33%" valign="top"><a href="tests/freight-06-time-clovis"><img src="pictures/freight-06-time-clovis.png" alt="Which train waits where, so that all trains together wait least?"></a><br><a href="tests/freight-06-time-clovis"><b>Which train waits where, so that all trains together wait least?</b></a><br>32 trains, 25 blocks, 11 passing places<br><sub>best plan 375, lower bound 375: solved, 1 program says so</sub></td>
<td width="33%" valign="top"><a href="tests/metro-06-time-line"><img src="pictures/metro-06-time-line.png" alt="When does each train leave a crowded line, so that riders wait least?"></a><br><a href="tests/metro-06-time-line"><b>When does each train leave a crowded line, so that riders wait least?</b></a><br>76,501 riders, 19 trains, 2 directions, 1,449 minutes<br><sub>best plan 1,239,075, lower bound 1,239,075: solved, 1 program says so</sub></td>
<td width="33%" valign="top"><a href="tests/road-17-control-rural-southern"><img src="pictures/road-17-control-rural-southern.png" alt="Which light is green, and for how long?"></a><br><a href="tests/road-17-control-rural-southern"><b>Which light is green, and for how long?</b></a><br>8 phases, 1,344 cars in 15 minutes<br><sub>best plan 50,866, lower bound 27,148: open</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/freight-03-blocks-ras2026-large"><img src="pictures/freight-03-blocks-ras2026-large.png" alt="Which blocks of cars does each yard build?"></a><br><a href="tests/freight-03-blocks-ras2026-large"><b>Which blocks of cars does each yard build?</b></a><br>233 groups, 174,658 cars, 41 yards<br><sub>best plan 20,023,671, lower bound 20,023,671: solved, 2 programs say so</sub></td>
<td width="33%" valign="top"><a href="tests/rail-23-crew-boston"><img src="pictures/rail-23-crew-boston.png" alt="How few crews can run this day, if every crew is home again in time?"></a><br><a href="tests/rail-23-crew-boston"><b>How few crews can run this day, if every crew is home again in time?</b></a><br>558 trains, 27 stations<br><sub>best plan 98, lower bound 98: solved, anybody can check it</sub></td>
<td width="33%" valign="top"><a href="tests/airport-gates-san-francisco"><img src="pictures/airport-gates-san-francisco.png" alt="How few gates for 1 airline and 1 day?"></a><br><a href="tests/airport-gates-san-francisco"><b>How few gates for 1 airline and 1 day?</b></a><br>260 flights, 180 stays at a gate<br><sub>best plan 29,019, lower bound 29,019: solved, anybody can check it</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/bus-15-vehicle-phoenix"><img src="pictures/bus-15-vehicle-phoenix.png" alt="How few buses can run this day?"></a><br><a href="tests/bus-15-vehicle-phoenix"><b>How few buses can run this day?</b></a><br>7,440 trips, 229 terminals<br><sub>best plan 591,462, lower bound 591,462: solved, anybody can check it</sub></td>
<td width="33%" valign="top"><a href="tests/metro-23-driver-network"><img src="pictures/metro-23-driver-network.png" alt="How few drivers can run this day, if nobody works longer than ten hours?"></a><br><a href="tests/metro-23-driver-network"><b>How few drivers can run this day, if nobody works longer than ten hours?</b></a><br>645 runs<br><sub>best plan 116, lower bound 116: solved, anybody can check it</sub></td>
<td width="33%" valign="top"><a href="tests/metro-05-time-station"><img src="pictures/metro-05-time-station.png" alt="Which train goes first into the tunnel?"></a><br><a href="tests/metro-05-time-station"><b>Which train goes first into the tunnel?</b></a><br>259 trains<br><sub>best plan 139,732.2, lower bound 139,732.2: solved, anybody can check it</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/metro-13-vehicle-station"><img src="pictures/metro-13-vehicle-station.png" alt="Which van picks up which rider?"></a><br><a href="tests/metro-13-vehicle-station"><b>Which van picks up which rider?</b></a><br>3 trains, 108 riders<br><sub>best plan 1,023, lower bound 1,023: solved, anybody can check it</sub></td>
<td width="33%" valign="top"><a href="tests/metro-09-track-yard"><img src="pictures/metro-09-track-yard.png" alt="Which train sleeps on which track of 4 yards?"></a><br><a href="tests/metro-09-track-yard"><b>Which train sleeps on which track of 4 yards?</b></a><br>55 trains, 66 tracks<br><sub>best plan 130, lower bound 130: solved, 2 programs say so</sub></td>
<td width="33%" valign="top"><a href="tests/metro-17-control-station"><img src="pictures/metro-17-control-station.png" alt="How long to hold each train to even out the gaps?"></a><br><a href="tests/metro-17-control-station"><b>How long to hold each train to even out the gaps?</b></a><br>108 trains<br><sub>best plan 79,431.4195, lower bound 79,431.4195: solved, anybody can check it</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/road-17-control-mill-us60"><img src="pictures/road-17-control-mill-us60.png" alt="Which light is green, and for how long?"></a><br><a href="tests/road-17-control-mill-us60"><b>Which light is green, and for how long?</b></a><br>3 phases, 758 cars in 10 minutes<br><sub>best plan 33,218, lower bound 33,218: solved, 1 program says so</sub></td>
<td width="33%" valign="top"><a href="tests/freight-06-time-waynoka"><img src="pictures/freight-06-time-waynoka.png" alt="Which train waits where, so that all trains together wait least?"></a><br><a href="tests/freight-06-time-waynoka"><b>Which train waits where, so that all trains together wait least?</b></a><br>32 trains, 24 blocks, 10 passing places<br><sub>best plan 240, lower bound 240: solved, 1 program says so</sub></td>
<td width="33%" valign="top"><a href="tests/metro-21-driver-station"><img src="pictures/metro-21-driver-station.png" alt="How few drivers have to start fresh?"></a><br><a href="tests/metro-21-driver-station"><b>How few drivers have to start fresh?</b></a><br>645 runs<br><sub>best plan 58, lower bound 58: solved, anybody can check it</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/freight-03-blocks-ras2026"><img src="pictures/freight-03-blocks-ras2026.png" alt="Which blocks of cars does each yard build?"></a><br><a href="tests/freight-03-blocks-ras2026"><b>Which blocks of cars does each yard build?</b></a><br>48 groups, 64,580 cars, 23 yards<br><sub>best plan 7,691,879, lower bound 7,691,879: solved, 2 programs say so</sub></td>
<td width="33%" valign="top"><a href="tests/freight-06-time-bluefield"><img src="pictures/freight-06-time-bluefield.png" alt="Which train waits where, so that all trains together wait least?"></a><br><a href="tests/freight-06-time-bluefield"><b>Which train waits where, so that all trains together wait least?</b></a><br>24 trains, 28 blocks, 10 passing places<br><sub>best plan 285, lower bound 285: solved, 1 program says so</sub></td>
<td width="33%" valign="top"><a href="tests/road-17-control-rural-us60"><img src="pictures/road-17-control-rural-us60.png" alt="Which light is green, and for how long?"></a><br><a href="tests/road-17-control-rural-us60"><b>Which light is green, and for how long?</b></a><br>3 phases, 231 cars in 3 minutes<br><sub>best plan 5,870, lower bound 5,870: solved, anybody can check it</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/metro-01-riders-station"><img src="pictures/metro-01-riders-station.png" alt="How bad does the queue on a platform get, on 99 days?"></a><br><a href="tests/metro-01-riders-station"><b>How bad does the queue on a platform get, on 99 days?</b></a><br>99 days, 1,881 hours<br><sub>no answer yet: waits for answers; 0 is perfect</sub></td>
</tr>
</table>
<!-- end -->

The same in one table, with all numbers: [TESTS.md](TESTS.md).

## One structure behind them

![One train alone is a path through space and time; the model falls into 32 blocks, one for each train, and 11,962 rows that tie them together; the best plan makes them wait for each other for 240 minutes](pictures/structure.png)

The middle picture is no sketch. It is the model of the [Waynoka line](tests/freight-06-time-waynoka) as a solver gets it, with its rows sorted by train. Each train alone is a shortest path. Only the shared track makes the problem hard.

The other tests are built in the same way: many pieces that are easy alone, and something that all of them share. If the shared thing gets a price, the pieces come apart again. Good prices give a good plan, and any prices give a lower bound that the judge can check.

| Test | One piece alone | What all share | What gets a price |
| --- | --- | --- | --- |
| [trains on one line](tests/freight-06-time-clovis) | a path through space and time | a track between two passing places | a minute on the track |
| [tunnel](tests/metro-05-time-station) | one train and its delay | the tunnel | a minute in the tunnel |
| [gates](tests/airport-gates-san-francisco) | the stay of a plane | the gates of the airline | a minute at a gate |
| [buses](tests/bus-15-vehicle-phoenix), [drivers](tests/metro-23-driver-network), [crews](tests/rail-23-crew-boston) | a day from start to end | the trips that have to be run | a trip |
| [freight cars](tests/freight-03-blocks-ras2026-large) | a way through the yards | enough cars for a block, tracks in a yard | a block, a track |
| [vans](tests/metro-13-vehicle-station) | one round trip | the riders | a rider |
| [traffic light](tests/road-17-control-rural-southern) | a walk through phases and time | the queues, which stay from one green to the next | a second of green |

This is also the question for a language model or a neural network: does it see the structure, or only the numbers? A plan or a set of prices may come from any method. The judge treats them alike. [learning](learning) has a small network that sets the prices of the tunnel in 2 milliseconds: on 50 new days its plans are 0.17% above the best value and its lower bounds 0.14% below.

## How high do the lower bounds reach?

![For each test the lower bound from the linear program, from general solvers in one minute, and from our best effort, as a share of the best known plan](pictures/bounds.png)

A plan is a claim: "this is possible". A lower bound is the other half: "nothing better than this is possible". Papers often give only the first. The picture shows the second, with three levels of effort: the linear program, where every solver starts; the best of five general solvers after one minute; and the best that we could do with programs made for the structure.

**Gap** = (best plan − best lower bound) / best plan. It needs no perfect solution: it says how far the plan can be from the best possible value at most. For the traffic lights the linear program reaches only 3% of the value, so nearly all the work is in the bound. One light with eight phases is still open: 46.6%.

The same effort on the side of the plans, ten open programs with one minute each:

![Eighteen tests, ten open programs, one minute each: who closes a test, who finds a plan, who finds none](results/open_programs.png)

More: [all runs](results/OPEN_PROGRAMS.md), [four levels of difficulty](LEVELS.md), and a [passport](results/passport.csv) for every test after the example of [MIPLIB 2017](https://doi.org/10.1007/s12532-020-00194-3): size, kinds of constraints, blocks, range of the numbers.

## Where the data are

![World map: 19 tests in the United States, the cities whose timetables we solved with the same program, and more than two thousand public timetables in the same form](pictures/world.png)

The 19 tests come from the United States. The form does not stop there: 2,665 active public timetables with a known place are listed in the [Mobility Database](https://mobilitydatabase.org) (1 January 2027), and one line turns any of them into a test and solves it.

```bash
python grade.py city my_feed.zip my-city
```

<!-- cities: written by grade.py build -->
We have done it for 64 timetables in 16 places, 139,168 trips in all. Each time the question is: how few vehicles can run this day? Each time the program finds the fewest and proves it. The largest bus timetable of each place:

| Place | Operator | Day | Trips | Without empty runs | Fewest buses, proven |
| --- | --- | --- | --- | --- | --- |
| Tokyo | Toei | 2027-01-13 | 15,043 | 1,043 | **878** |
| Barcelona | AMB | 2027-01-13 | 12,637 | 1,959 | **608** |
| Seattle | King County Metro | 2023-12-06 | 11,218 | 1,455 | **700** |
| Toulouse | Tisséo | 2027-01-13 | 9,360 | 618 | **515** |
| Vilnius | Vilnius Transport | 2027-01-13 | 9,027 | 516 | **392** |
| Atlanta | MARTA | 2021-10-13 | 8,216 | 423 | **372** |
| San Francisco Bay Area | SFMTA | 2024-01-17 | 8,006 | 533 | **422** |
| Tallinn | TLT | 2027-01-13 | 7,535 | 545 | **372** |
| Nantes | Naolib | 2027-01-13 | 7,269 | 501 | **416** |
| Lille | ilévia | 2027-01-13 | 6,663 | 873 | **477** |
| Krakow | ZTP | 2027-01-06 | 5,375 | 243 | **212** |
| Honolulu | TheBus | 2027-01-13 | 5,044 | 477 | **324** |
| Strasbourg | CTS | 2027-01-13 | 4,355 | 276 | **236** |
| Wellington | Metlink | 2027-01-13 | 3,731 | 507 | **297** |
| Washington DC | Annapolis | 2020-01-29 | 250 | 12 | **11** |

![Trips and fewest vehicles of all timetables, on a log scale](pictures/cities.png)

The rules are simple: a bus may change lines and drive empty between terminals, and it knows no depot, no charging and no break. So these numbers are a floor and no advice, and they do not say how many buses an operator has. All of them: [results/cities.csv](results/cities.csv). The timetables stay with their owners.
<!-- end of cities -->

## Nine modes, six decisions

![Table of modes and decisions: tests here, open data of others, and open squares](pictures/grid.png)

Dark squares have a test here, light ones have open data of others, and we link to them instead of copying: [LEVELS.md](LEVELS.md). An empty square is an invitation.

Which of these questions do researchers ask, and how do they solve them? [TransMAP](http://47.82.152.206/TransMAP/scheduling-network) is a map of transportation research that shows it paper by paper. We use it to find questions that are asked often and still have no test.

## Try it in a minute

```bash
git clone https://github.com/asu-trans-ai-lab/SchedulingNet.git
cd SchedulingNet
python grade.py simple                                       # does it work here? grades the example answers
python grade.py metro-05-time-station my_answer.csv          # grades your plan
python grade.py replay metro-05-time-station my_answer.csv   # what happens in it, event by event
python replicate.py --quick                                  # grades all stored plans and proofs again, about a minute
```

Without installing anything: [open the notebook in Colab](https://colab.research.google.com/github/asu-trans-ai-lab/SchedulingNet/blob/main/replicate.ipynb). Or look at the [web page](index.html) in this folder, where the trains move.

## Take part

| | |
| --- | --- |
| **Hand in a plan** | [paste it into a form](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=1-plan.yml); a program grades it and answers |
| **Hand in a lower bound** | prices, or a proof by cases; the judge works out what they prove |
| **Test a language model or an agent** | give it the folder of one test and nothing else from here, then grade the table that comes back |
| **Bring your city or your railway** | `grade.py city`, `grade.py crews`, `grade.py week`: [GUIDE.md](GUIDE.md#start-here) |
| **Say what is wrong** | [one remark is enough](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=3-comment.yml) |

Who did what is in [PEOPLE.md](PEOPLE.md), the papers behind each question are in [PAPERS.md](PAPERS.md), [TransMAP](http://47.82.152.206/TransMAP/scheduling-network) maps the research around them, and [NEIGHBORS.md](NEIGHBORS.md) leads to other collections such as [Hans Mittelmann's benchmarks](https://plato.asu.edu/bench.html), from which we learn.

## Limits today

- 19 tests. Passenger rail has one; trucks, robots and ships have none.
- On the three freight lines the trains and their times are made up, and cars reach the traffic lights evenly. Every page says what is real.
- Most tests know the whole day in advance. A dispatcher does not, and knows more rules than we wrote.
- For some tests anybody can check the proof, for others one or two programs say that the plan is the best.
- One lab keeps it. Nobody outside has repeated all results yet.

This is an intermediate version. [REVIEW.md](REVIEW.md) says what we ask of readers.

## Cite and reuse

[CITATION.cff](CITATION.cff) has the citation. Text, tables, pictures and results are under CC BY 4.0, programs under the [MIT License](LICENSE-CODE.txt), with credit to the Transportation+AI Lab, Arizona State University. Tables made from OpenStreetMap are under the Open Database License. The source data keep their own terms: [LICENSE-DATA.md](LICENSE-DATA.md).

The name is close to [ScheduleNet](https://arxiv.org/abs/2106.03051), a learning method for many agents; the two are not connected. These are tests of planning methods, not advice to an agency or an airline. None of them took part in it.
