# SchedulingNet

Scheduling questions from real timetables, streets, railways and airports, and a judge that counts every answer again. For new algorithms, solvers, AI models and students.

![Four best plans, drawn from the data here: trains on one line, crews and their day, a traffic light, freight cars through the yards](pictures/banner.png)

**[Goals](#what-we-are-after)** · **[Names](#how-a-test-is-named)** · **[Tests](#the-tests)** · **[One structure](#one-structure-behind-them)** · **[Lower bounds](#how-high-do-the-lower-bounds-reach)** · **[World map](#where-the-data-are)** · **[Try it](#try-it-in-a-minute)** · **[Take part](#take-part)** · **[Guide](docs/GUIDE.md)**

## What we are after

[ImageNet](https://doi.org/10.1109/CVPR.2009.5206848) gave computer vision one shared set of pictures, sorted in a hierarchy of names, and with it one way to compare. Transportation scheduling has good data sets, too, but each has its own form, and most papers compare on their own data. This is a small effort in the same direction. The goal is a long-term one:

1. **One shared set, sorted in a hierarchy.** Real networks, named by place, mode and decision, so that a method made for one city can be tried in another.
2. **Two sides for every question.** A plan, and a lower bound that says how good any plan can be. We give our best effort on both, and what is open stays marked as open.
3. **One ground for all methods.** Solvers, dynamic programming, reinforcement learning and language models hand in under the same rules, and a program checks every answer.

The set begins with 99 tests. Ninety-nine stands for many, and for not enough: the next ones have to come from other cities, other modes and other people.

A test is one folder: the question on one page, small tables, and an example that shows the form of an answer. The judge checks every rule, says what happens minute by minute, counts the value, and works out what a lower bound proves. It needs Python and nothing else.

*An open world model for transportation scheduling*: the rules are exact and written by hand, so a learned model can be tested against them.

## How a test is named

![The number 4001013-T05-5-01 taken apart: the place as a square inside a square inside a square, then mode and decision, size, and count](pictures/names.png)

The place follows [Google's S2 squares](https://s2geometry.io): a square is cut into four, each of them into four again. Two numbers that begin alike are near each other, and a shorter beginning is a larger region:

<!-- squares: written by grade.py build -->
| Number begins with | Where | Tests | Modes |
| --- | --- | --- | --- |
| `4001` | San Francisco Bay Area | 11 | metro 8, air 2, sea 1 |
| `4032` | Arizona, New Mexico, Colorado | 20 | road 17, air 2, freight rail 1 |
| `410` | eastern United States | 12 | air 9, bus 1, freight rail 1, rail 1 |
| `1222` | Kyushu, Japan | 5 | bus 2, metro 1, rail 1, sea 1 |
| `30000` | Tokyo and Ise Bay, Japan | 3 | metro 2, sea 1 |
| `2033` | France, from Normandy to the Alps | 11 | bus 7, metro 4 |
| `2032` | Poland, north and center | 4 | rail 2, bus 1, metro 1 |
<!-- end of squares -->

The category says who moves (ten modes) and what is decided (six decisions), each at one place, on a line, in a network or in a region. A number is given once and never changes.

```bash
python grade.py find 4001      # everything around San Francisco
python grade.py find F         # everything about freight rail
```

## The tests

![The best plans of all 99 tests side by side, each drawn from its tables](pictures/wall.png)

One small picture for each test, drawn by a program from its tables and its best stored plan ([tools/pictures.py](tools/pictures.py)). They ask 18 kinds of question under 14 sets of rules:

<!-- gallery: written by grade.py build -->
<table>
<tr>
<td width="33%" valign="top"><a href="docs/TESTS.md#which-train-waits-where-on-a-shared-track"><img src="pictures/freight-06-time-clovis.png" alt="Which train waits where, so that all trains together wait least? 32 trains, 25 blocks, 11 passing places"></a><br><a href="docs/TESTS.md#which-train-waits-where-on-a-shared-track"><b>Which train waits where on a shared track?</b></a><br>3 tests<br><sub>3 closed</sub></td>
<td width="33%" valign="top"><a href="docs/TESTS.md#how-few-crews-run-the-trains-and-are-home-again"><img src="pictures/rail-23-crew-boston.png" alt="How few crews can run this day, if every crew is home again in time? 558 trains, 27 stations"></a><br><a href="docs/TESTS.md#how-few-crews-run-the-trains-and-are-home-again"><b>How few crews run the trains and are home again?</b></a><br>7 tests<br><sub>5 closed, 2 open, gap 0.7% to 1.3%</sub></td>
<td width="33%" valign="top"><a href="docs/TESTS.md#how-few-train-sets-run-the-day"><img src="pictures/rail-15-vehicle-provence.png" alt="How few train sets can run this day? 661 trips, 38 terminals"></a><br><a href="docs/TESTS.md#how-few-train-sets-run-the-day"><b>How few train sets run the day?</b></a><br>3 tests<br><sub>3 closed</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/metro-05-time-station"><img src="pictures/metro-05-time-station.png" alt="Which train goes first into the tunnel? 259 trains"></a><br><a href="tests/metro-05-time-station"><b>Which train goes first into the tunnel?</b></a><br>1 test<br><sub>closed: plan and lower bound meet</sub></td>
<td width="33%" valign="top"><a href="tests/metro-06-time-line"><img src="pictures/metro-06-time-line.png" alt="When does each train leave a crowded line, so that riders wait least? 76,501 riders, 19 trains, 2 directions, 1,449 minutes"></a><br><a href="tests/metro-06-time-line"><b>When does each train leave a crowded line?</b></a><br>1 test<br><sub>closed: plan and lower bound meet</sub></td>
<td width="33%" valign="top"><a href="tests/metro-17-control-station"><img src="pictures/metro-17-control-station.png" alt="How long to hold each train to even out the gaps? 108 trains"></a><br><a href="tests/metro-17-control-station"><b>How long to hold a train, so that the gaps are even?</b></a><br>1 test<br><sub>closed: plan and lower bound meet</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/metro-09-track-yard"><img src="pictures/metro-09-track-yard.png" alt="Which train sleeps on which track of 4 yards? 55 trains, 66 tracks"></a><br><a href="tests/metro-09-track-yard"><b>Which train sleeps on which track?</b></a><br>1 test<br><sub>closed: plan and lower bound meet</sub></td>
<td width="33%" valign="top"><a href="tests/metro-21-driver-station"><img src="pictures/metro-21-driver-station.png" alt="How few drivers have to start fresh? 645 runs"></a><br><a href="tests/metro-21-driver-station"><b>Which driver takes the next train?</b></a><br>1 test<br><sub>closed: plan and lower bound meet</sub></td>
<td width="33%" valign="top"><a href="tests/metro-01-riders-station"><img src="pictures/metro-01-riders-station.png" alt="How bad does the queue on a platform get, on 99 days? 99 days, 1,881 hours"></a><br><a href="tests/metro-01-riders-station"><b>How long is the queue on a platform?</b></a><br>1 test<br><sub>waits for answers</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="tests/metro-23-driver-network"><img src="pictures/metro-23-driver-network.png" alt="How few drivers can run this day, if nobody works longer than ten hours? 645 runs"></a><br><a href="tests/metro-23-driver-network"><b>How few drivers, if nobody works longer than ten hours?</b></a><br>1 test<br><sub>closed: plan and lower bound meet</sub></td>
<td width="33%" valign="top"><a href="docs/TESTS.md#how-few-metro-and-tram-drivers-are-home-again-in-time"><img src="pictures/metro-23-driver-tokyo.png" alt="How few drivers can run this day, if every driver is home again in time? 1,892 trips, 13 stations"></a><br><a href="docs/TESTS.md#how-few-metro-and-tram-drivers-are-home-again-in-time"><b>How few metro and tram drivers are home again in time?</b></a><br>11 tests<br><sub>5 closed, 6 open, gap 1.6% to 3.8%</sub></td>
<td width="33%" valign="top"><a href="docs/TESTS.md#how-few-bus-drivers-are-home-again-in-time"><img src="pictures/bus-23-driver-amiens.png" alt="How few drivers can run this day, if every driver is home again in time? 1,421 trips, 47 stations"></a><br><a href="docs/TESTS.md#how-few-bus-drivers-are-home-again-in-time"><b>How few bus drivers are home again in time?</b></a><br>7 tests<br><sub>3 closed, 4 open, gap 0.7% to 1.8%</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="docs/TESTS.md#how-few-buses-run-the-day"><img src="pictures/bus-15-vehicle-phoenix.png" alt="How few buses can run this day? 7,440 trips, 229 terminals"></a><br><a href="docs/TESTS.md#how-few-buses-run-the-day"><b>How few buses run the day?</b></a><br>18 tests<br><sub>18 closed</sub></td>
<td width="33%" valign="top"><a href="docs/TESTS.md#how-few-ships-run-the-day"><img src="pictures/ferry-15-vehicle-san-francisco.png" alt="How few ships can run this day? 208 trips, 11 terminals"></a><br><a href="docs/TESTS.md#how-few-ships-run-the-day"><b>How few ships run the day?</b></a><br>4 tests<br><sub>4 closed</sub></td>
<td width="33%" valign="top"><a href="tests/metro-13-vehicle-station"><img src="pictures/metro-13-vehicle-station.png" alt="Which van picks up which rider? 3 trains, 108 riders"></a><br><a href="tests/metro-13-vehicle-station"><b>Which van picks up which rider?</b></a><br>1 test<br><sub>closed: plan and lower bound meet</sub></td>
</tr>
<tr>
<td width="33%" valign="top"><a href="docs/TESTS.md#how-few-gates-for-one-airline-and-one-day"><img src="pictures/airport-gates-atlanta.png" alt="How few gates for 1 airline and 1 day? 1,301 flights, 798 stays at a gate"></a><br><a href="docs/TESTS.md#how-few-gates-for-one-airline-and-one-day"><b>How few gates for one airline and one day?</b></a><br>17 tests<br><sub>17 closed</sub></td>
<td width="33%" valign="top"><a href="docs/TESTS.md#which-light-is-green-and-for-how-long"><img src="pictures/road-17-control-rural-southern.png" alt="Which light is green, and for how long? 8 phases, 1,344 cars in 15 minutes"></a><br><a href="docs/TESTS.md#which-light-is-green-and-for-how-long"><b>Which light is green, and for how long?</b></a><br>17 tests<br><sub>14 closed, 3 open, gap 19.3% to 30.0%</sub></td>
<td width="33%" valign="top"><a href="docs/TESTS.md#which-freight-cars-travel-together"><img src="pictures/freight-03-blocks-ras2026-large.png" alt="Which blocks of cars does each yard build? 233 groups, 174,658 cars, 41 yards"></a><br><a href="docs/TESTS.md#which-freight-cars-travel-together"><b>Which freight cars travel together?</b></a><br>4 tests<br><sub>3 closed, 1 open, gap 3.1%</sub></td>
</tr>
</table>
<!-- end -->

*Closed* means that the plan and the lower bound meet, so nobody can find a better plan. All 99 with their numbers: [TESTS.md](docs/TESTS.md). To look around, with a search by place: the [web page](index.html) in this folder.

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
| [traffic light](tests/road-17-control-rural-southern) | the best plan for three lanes | the light, which shows one phase at a time | a second of green |

This is also the question for a language model or a neural network: does it see the structure, or only the numbers? A plan or a set of prices may come from any method. The judge treats them alike. [learning](learning) has a small network that sets the prices of the tunnel in 2 milliseconds: on 50 new days its plans are 0.17% above the best value and its lower bounds 0.14% below.

## How high do the lower bounds reach?

![For each kind of question the lower bounds of its tests: from the linear program, from general solvers in one minute, and from our best effort, as a share of the best known plan](pictures/bounds.png)

A plan is a claim: "this is possible". A lower bound is the other half: "nothing better than this is possible". Papers often give only the first. The picture shows the second, one mark for each test and level of effort: the linear program, where every solver starts; general solvers after one minute; and the best that we could do with programs made for the structure.

**Gap** = (best plan − best lower bound) / best plan. It needs no perfect solution: it says how far the plan can be from the best possible value at most. Three things can be seen in the picture:

- **About half of the tests are easy.** For gates, buses, ferries and train sets the linear program alone gives the best value. They are there for first attempts, for students and for language models.
- **Crews and drivers are nearly closed.** Whole days as columns leave one to four people between the plan and the lower bound in 12 of 26 networks.
- **The widest gaps are at the traffic lights.** There the linear program reaches only 3% of the value. If the lanes are split into small teams, and prices for every second of green bring the teams to one plan, the bound rises: for [Rural Road at Southern Avenue](tests/road-17-control-rural-southern) from 27,148 to 41,058 seconds, where the best plan costs 50,866 ([how it works](solvers/light_prices.cpp)). Fourteen of the 17 lights are closed; the other three have gaps of 19% to 30%.

On the side of the plans: eighteen of the tests, ten open programs, one minute each:

![Eighteen tests, ten open programs, one minute each: who closes a test, who finds a plan, who finds none](results/open_programs.png)

More: [all runs](results/OPEN_PROGRAMS.md), [four levels of difficulty](docs/LEVELS.md), and a [passport](results/passport.csv) for every test after the example of [MIPLIB 2017](https://doi.org/10.1007/s12532-020-00194-3): size, kinds of constraints, blocks, range of the numbers.

## Where the data are

![World map: the tests, the cities whose timetables we solved with the same program, and more than two thousand public timetables in the same form](pictures/world.png)

The tests come from the United States, Japan, France, Poland, Finland, England, Italy, Canada and New Zealand, and one from the trains between London, Paris, Brussels, Amsterdam and Cologne. The form does not stop there: 2,665 active public timetables with a known place are listed in the [Mobility Database](https://mobilitydatabase.org) (1 January 2027), and one line turns any of them into a test and solves it.

```bash
python grade.py city my_feed.zip my-city
```

<!-- cities: written by grade.py build -->
We have done it for 69 timetables in 21 places, 189,011 trips in all. Each time the question is: how few vehicles can run this day? Each time the program finds the fewest and proves it. The largest bus timetable of each place:

| Place | Operator | Day | Trips | Without empty runs | Fewest buses, proven |
| --- | --- | --- | --- | --- | --- |
| Tokyo | Toei | 2027-01-13 | 15,043 | 1,043 | **878** |
| Auckland | Auckland Transport | 2027-01-13 | 14,560 | 1,605 | **911** |
| Barcelona | AMB | 2027-01-13 | 12,637 | 1,959 | **608** |
| Seattle | King County Metro | 2023-12-06 | 11,218 | 1,455 | **700** |
| Zagreb | ZET | 2027-01-13 | 9,724 | 292 | **251** |
| Toulouse | Tisséo | 2027-01-13 | 9,360 | 618 | **515** |
| Vilnius | Vilnius Transport | 2027-01-13 | 9,027 | 516 | **392** |
| Sofia | Sofia Traffic | 2027-01-13 | 8,905 | 449 | **398** |
| Adelaide | Adelaide Metro | 2027-01-13 | 8,595 | 1,287 | **721** |
| Atlanta | MARTA | 2021-10-13 | 8,216 | 423 | **372** |
| Denver | RTD | 2027-01-13 | 8,059 | 797 | **528** |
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

Dark squares have a test here, light ones have open data of others, and we link to them instead of copying: [LEVELS.md](docs/LEVELS.md). An empty square is an invitation.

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
| **Bring your city or your railway** | `grade.py city`, `grade.py crews`, `grade.py week`: [GUIDE.md](docs/GUIDE.md#start-here) |
| **Say what is wrong** | [one remark is enough](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=3-comment.yml) |

Who did what is in [PEOPLE.md](docs/PEOPLE.md), the papers behind each question are in [PAPERS.md](docs/PAPERS.md), [TransMAP](http://47.82.152.206/TransMAP/scheduling-network) maps the research around them, and [NEIGHBORS.md](docs/NEIGHBORS.md) leads to other collections such as [Hans Mittelmann's benchmarks](https://plato.asu.edu/bench.html), from which we learn.

## Limits today

- 99 tests, but only 14 sets of rules. Gates, buses, drivers and traffic lights make up 71 of them. Trucks and robots have none, and for ships there are only ferries.
- Every kind of question has the same rules everywhere. Real rules of work, depots and gates differ from place to place.
- On the three freight lines the trains and their times are made up, and cars reach the traffic lights evenly. Every page says what is real.
- Most tests know the whole day in advance. A dispatcher does not, and knows more rules than we wrote.
- For 61 tests anybody can check the proof of the lower bound with the judge. For the traffic lights and some others it is the word of one or two programs.
- One lab keeps it. Nobody outside has repeated all results yet.

This is an intermediate version. [REVIEW.md](docs/REVIEW.md) says what we ask of readers.

## Cite and reuse

[CITATION.cff](CITATION.cff) has the citation. Text, tables, pictures and results are under CC BY 4.0, programs under the [MIT License](LICENSE-CODE.txt), with credit to the Transportation+AI Lab, Arizona State University. Tables made from OpenStreetMap are under the Open Database License. The source data keep their own terms: [LICENSE-DATA.md](LICENSE-DATA.md).

The name is close to [ScheduleNet](https://arxiv.org/abs/2106.03051), a learning method for many agents; the two are not connected. These are tests of planning methods, not advice to an agency or an airline. None of them took part in it.
