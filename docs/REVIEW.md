# Please review this version

Version 0.7 is an intermediate version: everything runs and is graded, but names, rules and files can still change. Now is the best time to tell us what is wrong. One remark is enough.

## In fifteen minutes

1. Read one page: [the light at Rural Road and US 60](../tests/road-17-control-rural-us60).
2. Download its folder, open `index.html`, change the greens, and let it walk through all plans.
3. Run `python replicate.py --quick`: every stored plan and every proof is counted again. `python replicate.py --install` solves everything again too.
4. Give one file to your own solver: [`models/road-17-control-rural-us60.mps.gz`](../models) or the [GAMS source](../models/road-17-control-rural-us60.gms).
5. [Open an issue](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=3-comment.yml) with what you found, good or bad.

## What we ask

**If you wrote one of the papers in [PAPERS.md](PAPERS.md)**

- Is our one sentence on your paper right? Does the test ask what you asked, or something easier?
- Which rule would you add first, and do you know open data for it?

**If you test solvers or keep a library of instances**

- Do all eighteen model files load, and does your best value equal the one in [the table of results](../results)?
- Which files are worth keeping for a solver test, and which are too easy? What size and what time limit would you choose?
- Is the information next to each file enough: size, best value, bound, who proved it, terms of use?
- Does your solver find out that no plan exists? `python grade.py twin TEST` writes the same model with a limit just below the best value.
- Is anything in the numbers unpleasant: scaling, bounds, tolerances, names?

**If you use GAMS**

- Does the source run as it is with your version and your MIP solver? Is it easy to read?
- Would you write the network, the queue or the output in another way?

**If you write mixed-integer programs**

- The floor of the traffic-light model is weak. The prices of its linear program prove 139 where the best plan costs 5,870. Prices between teams of lanes do much better ([`solvers/light_prices.cpp`](../solvers/light_prices.cpp)). Is there a formulation or a family of cuts that does as well?

**If you know dynamic programs and bounds**

- The walk drops a plan if another one at the same phase and time has waited no longer and has no longer queue in any lane group. Do you agree that this is safe? The judge uses the same rule: [`judge/bound.py`](../judge/bound.py), function `walk`.
- What would you do for eight phases and seventeen minutes?

**If you know traffic lights**

- Are the rules fair? Shortest green, clearance, green that stays on when both phases serve a lane, any phase after any other.
- Against what should a new method be measured: the fixed plan, the longest queue, or the best known plan alone?

**If you plan at an agency, an airport or a railroad**

- Read [USE.md](USE.md). Which rule that we left out makes a test useless for you?
- For the buses: garages, breaks of drivers, chargers, who may use which bus. Which one comes first?

**If you train or test AI models**

- Does the folder of a test hold all that a model needs, and nothing that gives the answer away?

## What we know is not good enough yet

- Cars come evenly. On the street they come in groups from the light before.
- No time is lost when a queue starts to move, and queues have no length: they do not block a side street.
- **Buses**: one fleet for the whole region, no garages, no breaks, no chargers. In 48 groups of trips where agencies publish their own vehicle work, their plans had 3,981 vehicles on the road at once; our rules need 3,666. In 7 of the 48 the agency's number is below ours. Part of it is speed: with empty runs at 80 instead of 30 km/h it is 4 of 48. And the two numbers are not quite the same: ours is all vehicles of the day, theirs the busiest minute.
- **Freight**: the cars are worked out from public statistics, there are no trains, crews or days, and the example answer leaves most groups behind.
- The example answers are ours. They show the form of an answer and say nothing about what an agency does today.
- 99 tests in 16 of 240 squares, with 14 sets of rules. No truck or robot yet, and no test joins two questions. About half of the tests are easy for a general solver: the linear program alone already gives the best value for gates, buses, ferries and train sets.
- The rules of work are the same everywhere: 10 hours a day, or 13 with a long rest at home, and the federal hours of the United States for train crews in every country. Real rules differ. Vehicles and drivers in one plan, or planes and crews, is what many papers ask for: see [PAPERS.md](PAPERS.md).
- **Passenger rail**: the crews of Boston follow a short form of the federal rules; home stations, meals, pay and labor agreements are missing. The crowded line is one queue for each direction: riders who get off on the way and make room are not in it.
- **Trains on one line**: the lines are real, the trains and their times are made up. There are no other routes, no lengths of trains, no crews, and a waiting train always finds room at a passing place.
- The tunnel hardly tells methods apart. First come, first served is 0.4% above the best plan on the public day and 0.9% on twelve new days; a rule that hears of delays 5 minutes before reaches the best plan on all of them. A network of tunnels and junctions would be another matter.
- A plan is compared by its value alone. `grade.py late` shows that plans of the same value stand late trains very differently.
- No language model, agent or graph network has been tested, and nobody outside our lab has handed in a result.
- One light at a time. A corridor needs lights that know of each other.
- The rule of the longest queue fails on the smallest light: seven cars are left at the end.
- The best plan for Mill Avenue is proven by our C++ program only. The Python judge would need too long to repeat it.
- The lanes, cars and phases are those of a signal file, not of a count on a given day.

## Open problems

| Problem | What is known | What would help |
| --- | --- | --- |
| [Rural Road at Southern Avenue](../tests/road-17-control-rural-southern): 8 phases, 1,344 cars | the best plan costs 50,866, no plan is below 27,148: a gap of 46.6% of the best plan. HiGHS found no plan in five minutes | a better plan, or a higher floor |
| Whole days of drivers with all rules of an agreement: meals, split days, overtime, pay | with breaks and a longest day alone, columns close it in seconds | the rules in numbers, from an agency or a union |
| A strong model for one light | the linear program is far below the best plan | cuts, another choice of columns |
| A short proof for [Mill Avenue at US 60](../tests/road-17-control-mill-us60) | 33,218 is the best plan, by one program | a second program that says so, or a proof that the judge can check |
| [Trains on the tracks of four yards](../tests/metro-09-track-yard) | two solvers prove 130; prices alone prove 24 | a proof that anybody can check |
| Files that are hard but not hopeless | a good open solver should need between a minute and two hours; the larger rail test does, most others do not | a test of yours, or a rule that makes one of ours real and hard |
| From one light to four on Rural Road | not here yet | say how you would couple them |

## What happens with your review

We answer every issue in public, and every change goes into [CHANGELOG.md](../CHANGELOG.md) with the name of whoever asked for it, if you like. Your review also counts in [PEOPLE.md](PEOPLE.md). A result comes in as a [pull request](../CONTRIBUTING.md) and is graded again by a program.
