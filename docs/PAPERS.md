# The papers behind the tests

A test is only worth something if it asks what the field asks. This list says for 70 papers what they ask of a good plan, which test asks it here, and what is still missing. 29 of them have a test; the others are work to do.

**Everybody can add to it**: [fill in the form](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=4-paper.yml), or `python grade.py paper DOI ...` and a pull request. Yours or somebody else's, old or new. If we got your paper wrong, tell us; you know it best.

How to read it: *Asks* is one sentence in our own words, never a quote. *Read* says how far whoever wrote it had read. The order is that of the [scheduling map](map.svg); it is no ranking, and a paper that is not here is only not here yet. `T23` is a square: city transit, drivers, network.

## City transit: who travels

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Ceder (1984)](https://doi.org/10.1016/0191-2607%2884%2990019-0), Bus frequency determination using passenger count data, *Transportation Research Part A* | T01 | How often does a line have to run, given the counts of riders on board? | [metro-01-riders-station](../tests/metro-01-riders-station) | the test forecasts the queue on a platform; how often to run is not decided yet | only the title: who reads it? |

## City transit: timetable

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Murota (2003)](https://doi.org/10.1137/1.9780898718508), Discrete Convex Analysis, *SIAM* | T06 | When is a plan that no small change improves the best one of all? | [metro-06-time-line](../tests/metro-06-time-line) | nothing: it is the theory behind the program | only the title: who reads it? |
| [Liebchen (2008)](https://doi.org/10.1287/trsc.1080.0240), The first optimized railway timetable in practice, *Transportation Science* | T07 | A timetable from mathematical programs that a city really runs every day, compared with the one before it. | no test yet | comparison with the plan that is in use; ours are simple plans of our own | abstract |
| [Niu, Zhou (2013)](https://doi.org/10.1016/j.trc.2013.08.016), Optimizing urban rail timetable under time-dependent demand and oversaturated conditions, *Transportation Research Part C* | T06, T02 | A timetable for riders who come in waves, with trains so full that some have to wait for the next one. | no test yet | no test decides a timetable against riders who are left behind | only the title: who reads it? |
| [Barrena, Canca, Coelho, Laporte (2014)](https://doi.org/10.1016/j.cor.2013.11.003), Exact formulations and algorithm for the train timetabling problem with dynamic demand, *Computers & Operations Research* | T06 | Which timetable keeps the waiting small when demand changes through the day, with proof? | [metro-06-time-line](../tests/metro-06-time-line) | speed of the trains as a decision | only the title: who reads it? |
| [Guo, Sun, Wu, Jin, Zhou et al. (2016)](https://doi.org/10.1016/j.trb.2016.11.005), Multiperiod-based timetable optimization for metro transit networks, *Transportation Research Part B* | T07 | A timetable for a whole network that changes well from one period of the day to the next. | no test yet | - | only the title: who reads it? |
| [Yin, Yang, Tang, Gao, Ran (2017)](https://doi.org/10.1016/j.trb.2017.01.001), Dynamic passenger demand oriented metro train scheduling with energy-efficiency and waiting time minimization: mixed-integer linear programming approaches, *Transportation Research Part B* | T06 | Count the energy of the trains and the waiting of the riders in one plan. | no test yet | energy is in no test | only the title: who reads it? |
| [Shang, Yang, Yao, Tong, Yang et al. (2022)](https://doi.org/10.1016/j.trc.2022.103877), Integrated optimization model for hierarchical service network design and passenger assignment in an urban rail transit network, *Transportation Research Part C* | T07, T03 | Choose the services of a network and the ways of its riders together. | no test yet | no test joins riders and trains | only the title: who reads it? |

## City transit: track or gate

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Freling, Lentink, Kroon, Huisman (2005)](https://doi.org/10.1287/trsc.1030.0076), Shunting of passenger train units in a railway station, *Transportation Science* | T09, R09 | Match arriving with departing trains and park them so that none stands in the way; also types of units, splitting and joining, tracks open at both ends. | [metro-09-track-yard](../tests/metro-09-track-yard) | one type of train, dead-end tracks only, no splitting and joining | whole paper |
| [Kroon, Lentink, Schrijver (2008)](https://doi.org/10.1287/trsc.1080.0243), Shunting of passenger train units: an integrated approach, *Transportation Science* | T09, R09 | Decide the matching and the parking in one model, with trains of several units and tracks that open on two sides. | [metro-09-track-yard](../tests/metro-09-track-yard) | trains of several units; tracks open on two sides | abstract |
| [Shen, Gu, Hu, Xiao (2023)](https://doi.org/10.1016/j.trc.2023.104269), Efficient heuristic methods for berth allocation at multi-line, multi-berth curbside bus stops, *Transportation Research Part C* | T09 | Which bus line stops at which berth, where buses block each other. | no test yet | no bus stop yet | only the title: who reads it? |

## City transit: vehicles

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Ceder, Stern (1981)](https://doi.org/10.1287/trsc.15.4.338), Deficit function bus scheduling with deadheading trip insertions for fleet size reduction, *Transportation Science* | T15 | Fewer buses through well placed empty runs, in a way that schedulers can follow; also garages, refueling and drivers. | [bus-15-vehicle-phoenix](../tests/bus-15-vehicle-phoenix) | garages, refueling, drivers | abstract |
| [Stern, Ceder (1983)](https://doi.org/10.1287/trsc.17.4.471), An improved lower bound to the minimum fleet size problem, *Transportation Science* | T15 | A floor for the number of buses that holds when empty runs are allowed. | [bus-15-vehicle-phoenix](../tests/bus-15-vehicle-phoenix) | - | abstract |
| [Bunte, Kliewer (2009)](https://doi.org/10.1007/s12469-010-0018-5), An overview on vehicle scheduling models, *Public Transport* | T15 | Which models there are for buses, with one garage or many. | [bus-15-vehicle-phoenix](../tests/bus-15-vehicle-phoenix) | several garages and types of buses | only the title: who reads it? |
| [Adler, Mirchandani (2016)](https://doi.org/10.1287/trsc.2015.0615), The vehicle scheduling problem for fleets with alternative-fuel vehicles, *Transportation Science* | T15 | Buses with little fuel on board that can fill up only at fixed places. | no test yet | range and charging | abstract |
| [Wu, Lin, Liu, Jin (2021)](https://doi.org/10.1016/j.trb.2021.11.007), The multi-depot electric vehicle scheduling problem with power grid characteristics, *Transportation Research Part B* | T15 | Electric buses from several garages, and what charging does to the power grid. | no test yet | charging and the grid | only the title: who reads it? |

## City transit: control

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Daganzo (2009)](https://doi.org/10.1016/j.trb.2009.04.002), A headway-based approach to eliminate bus bunching: systematic analysis and comparisons, *Transportation Research Part B* | T17, T18 | Hold vehicles by a simple rule that looks at the gaps, so that they do not bunch. | [metro-17-control-station](../tests/metro-17-control-station) | the test plans one station with all delays known; a rule has to act without knowing them | only the title: who reads it? |
| [Cats, Larijani, Koutsopoulos, Burghout (2011)](https://doi.org/10.3141/2216-06), Impacts of holding control strategies on transit performance: bus simulation model analysis, *Transportation Research Record* | T17, T18 | Compare rules for holding on a whole line: where to hold, how even the gaps get, what riders and drivers feel of it. | [metro-17-control-station](../tests/metro-17-control-station) | several stops, crowding, reliefs of drivers | whole paper |
| [Delgado, Muñoz, Giesen (2012)](https://doi.org/10.1016/j.trb.2012.04.005), How much can holding and/or limiting boarding improve transit performance?, *Transportation Research Part B* | T17, T18 | How much holding is worth, alone and together with a limit on who gets on. | [metro-17-control-station](../tests/metro-17-control-station) | a limit on boarding | only the title: who reads it? |
| [Yin, Tang, Yang, Gao, Ran (2016)](https://doi.org/10.1016/j.trb.2016.05.009), Energy-efficient metro train rescheduling with uncertain time-variant passenger demands: an approximate dynamic programming approach, *Transportation Research Part B* | T18 | Change the running trains while the number of riders is uncertain, and save energy. | no test yet | uncertain riders, energy | only the title: who reads it? |
| [Dai, Liu, Chen, Guo, Ma (2019)](https://doi.org/10.1016/j.trb.2019.05.001), A predictive headway-based bus-holding strategy with dynamic control point selection: a cooperative game theory approach, *Transportation Research Part B* | T18 | Choose anew at which stops buses are held, from a forecast of the gaps. | no test yet | the place of holding as a decision | only the title: who reads it? |

## City transit: drivers and crews

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Smith, Wren (1988)](https://doi.org/10.1016/0191-2607%2888%2990022-2), A bus crew scheduling system using a set covering formulation, *Transportation Research Part A* | T23, T21 | Choose whole duties of drivers so that every piece of work is covered. | [metro-21-driver-station](../tests/metro-21-driver-station), [metro-23-driver-network](../tests/metro-23-driver-network) | - | only the title: who reads it? |
| [Desrochers, Soumis (1989)](https://doi.org/10.1287/trsc.23.1.1), A column generation approach to the urban transit crew scheduling problem, *Transportation Science* | T23 | Whole legal workdays as columns, under the rules of a union agreement; new ones come from a shortest path with limits. | [metro-23-driver-network](../tests/metro-23-driver-network) | more rules of the agreement: meals, split days, overtime, pay | abstract |
| [Ramalhinho, Paixão, Portugal (2001)](https://doi.org/10.1287/trsc.35.3.331.10147), Multiobjective metaheuristics for the bus driver scheduling problem, *Transportation Science* | T23 | Duties of drivers that are good in several ways at once, not only few. | no test yet | a second goal besides the number of drivers | abstract |
| [Zhou, Xu, Long, Ding (2021)](https://doi.org/10.1016/j.trc.2021.102975), Integrated optimization approach to metro crew scheduling and rostering, *Transportation Research Part C* | T23 | The duties of a day and who works on which days, in one plan. | no test yet | more than one day | only the title: who reads it? |

## On demand: vehicles

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Cordeau (2006)](https://doi.org/10.1287/opre.1060.0283), A branch-and-cut algorithm for the dial-a-ride problem, *Operations Research* | D15, T13 | Tours for shared rides with time windows, a longest ride and a longest tour, at least cost. | [metro-13-vehicle-station](../tests/metro-13-vehicle-station) | one station only; the tours are short | abstract |

## Passenger rail: timetable

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Kroon, Huisman, Abbink, Fioole, Fischetti et al. (2009)](https://doi.org/10.1287/inte.1080.0409), The new Dutch timetable: the OR revolution, *INFORMS Journal on Applied Analytics* | R07 | A new timetable for a busy national network that has room for growth and stands small delays. | no test yet | no passenger rail test at all yet | abstract |
| [Harrod (2012)](https://doi.org/10.1016/j.sorms.2012.08.002), A tutorial on fundamental model structures for railway timetable optimization, *Surveys in Operations Research and Management Science* | R06, F06 | Which kinds of models are there for train timetables? | [freight-06-time-clovis](../tests/freight-06-time-clovis), [freight-06-time-waynoka](../tests/freight-06-time-waynoka), [freight-06-time-bluefield](../tests/freight-06-time-bluefield) | one kind of model is here, time steps; the others can be added by anybody | abstract |
| [Robenek, Azadeh, Maknoon, de Lapparent, Bierlaire (2018)](https://doi.org/10.1016/j.trb.2018.03.002), Train timetable design under elastic passenger demand, *Transportation Research Part B* | R06, R02 | A timetable for riders who stay away if it does not suit them. | no test yet | no passenger rail test at all yet | only the title: who reads it? |

## Passenger rail: track or gate

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Zhang, Zhang, D’Ariano, Bosi, Lu et al. (2023)](https://doi.org/10.1016/j.trc.2023.104160), Optimal platforming, routing, and scheduling of trains and locomotives in a rail passenger station yard, *Transportation Research Part C* | R09 | Platforms, ways through the station and locomotives, all in one plan. | no test yet | no passenger rail test at all yet | only the title: who reads it? |

## Passenger rail: vehicles

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Wagenaar, Kroon, Schmidt (2017)](https://doi.org/10.1287/trsc.2016.0701), Maintenance appointments in railway rolling stock rescheduling, *Transportation Science* | R15 | After a disruption, bring trains back into a plan in which each still gets to its workshop on time. | no test yet | maintenance; no passenger rail test at all yet | abstract |

## Passenger rail: control

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [D’Ariano, Pacciarelli, Pranzo (2007)](https://doi.org/10.1016/j.ejor.2006.10.034), A branch and bound algorithm for scheduling trains in a railway network, *European Journal of Operational Research* | R19, T05 | The order of delayed trains over many tracks and junctions of a network, to the best one. | [metro-05-time-station](../tests/metro-05-time-station) | one junction instead of a network | only the title: who reads it? |
| [Corman, D’Ariano, Pacciarelli, Pranzo (2010)](https://doi.org/10.1016/j.trb.2009.05.004), A tabu search algorithm for rerouting trains during rail operations, *Transportation Research Part B* | R19 | Late trains may also take another way, not only another order. | no test yet | another way for a train | only the title: who reads it? |
| [Corman, Meng (2015)](https://doi.org/10.1109/tits.2014.2358392), A review of online dynamic models and algorithms for railway traffic management, *IEEE Transactions on Intelligent Transportation Systems* | R19, T17 | Decide while news about delays comes in step by step and is never complete. | no test yet | all delays are known beforehand; `--days` makes new days, but not news that comes step by step | abstract |
| [Xu, Corman, Peng, Luan (2017)](https://doi.org/10.1016/j.trb.2017.05.008), A train rescheduling model integrating speed management during disruptions of high-speed traffic under a quasi-moving block system, *Transportation Research Part B* | R18 | New times and new speeds of fast trains together, when part of the line is disturbed. | no test yet | speed as a decision | only the title: who reads it? |

## Passenger rail: drivers and crews

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Caprara, Fischetti, Toth, Vigo, Guida (1997)](https://doi.org/10.1007/bf02614314), Algorithms for railway crew management, *Mathematical Programming* | R23 | How do crews cover all trains, day by day and then week by week? | [rail-23-crew-boston](../tests/rail-23-crew-boston) | weeks and rosters; nights away from home | only the title: who reads it? |
| [Caprara, Fischetti, Toth (1999)](https://doi.org/10.1287/opre.47.5.730), A Heuristic Method for the Set Covering Problem, *Operations Research* | R23 | How to choose few crew days that cover all trains when there are very many to choose from? | [rail-23-crew-boston](../tests/rail-23-crew-boston) | nothing: it is a method | only the title: who reads it? |
| [Veelenturf, Potthoff, Huisman, Kroon, Maróti et al. (2014)](https://doi.org/10.1287/trsc.2014.0545), A quasi-robust optimization approach for crew rescheduling, *Transportation Science* | R23 | New duties for crews when nobody knows how long the disruption lasts. | no test yet | several possible lengths of a disruption | abstract |
| [van Rossum, Dollevoet, Huisman (2025)](https://doi.org/10.1287/trsc.2024.1013), Benders decomposition for robust tactical railway crew scheduling, *Transportation Science* | R23 | Tell crews early when they will work, and still have room for the changes of each day. | no test yet | days that differ from each other | abstract |

## Freight rail: who travels

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Keaton (1991)](https://doi.org/10.1016/0191-2607%2891%2990014-h), Service-cost tradeoffs for carload freight traffic in the U.S. rail industry, *Transportation Research Part A* | F03 | What better service costs in carload freight. | no test yet | transit time of the cars has no price in our tests | only the title: who reads it? |
| [Barnhart, Jin, Vance (2000)](https://doi.org/10.1287/opre.48.4.603.12416), Railroad blocking: a network design application, *Operations Research* | F03 | Which yard builds which blocks, with limits at each yard, and a floor from relaxed limits. | [freight-03-blocks-ras2026](../tests/freight-03-blocks-ras2026), [freight-03-blocks-ras2026-large](../tests/freight-03-blocks-ras2026-large) | - | abstract |
| [Ahuja, Jha, Liu (2007)](https://doi.org/10.1287/inte.1070.0295), Solving real-life railroad blocking problems, *INFORMS Journal on Applied Analytics* | F03 | A blocking plan for a whole railroad with fewer handlings of the cars. | [freight-03-blocks-ras2026](../tests/freight-03-blocks-ras2026), [freight-03-blocks-ras2026-large](../tests/freight-03-blocks-ras2026-large) | the size of a whole railroad | abstract |

## Freight rail: timetable

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Zhou, Zhong (2007)](https://doi.org/10.1016/j.trb.2006.05.003), Single-track train timetabling with guaranteed optimality: Branch-and-bound algorithms with enhanced lower bounds, *Transportation Research Part B* | F06, R06 | Which train waits at which siding on a single-track line, with a proof? | [freight-06-time-clovis](../tests/freight-06-time-clovis), [freight-06-time-waynoka](../tests/freight-06-time-waynoka), [freight-06-time-bluefield](../tests/freight-06-time-bluefield) | the line has two tracks almost everywhere, and trains do not stop for riders | abstract |
| [Cacchiani, Caprara, Toth (2010)](https://doi.org/10.1016/j.trb.2009.07.007), Scheduling extra freight trains on railway networks, *Transportation Research Part B* | F07 | Fit extra freight trains into a network where other trains have their times. | no test yet | no freight train has a time yet | only the title: who reads it? |
| [Meng, Zhou (2014)](https://doi.org/10.1016/j.trb.2014.05.005), Simultaneous train rerouting and rescheduling on an N-track network: A model reformulation with network-based cumulative flow variables, *Transportation Research Part B* | F07, R19, F19 | Which train goes first, on which track and by which route, when the day goes wrong? | [freight-06-time-clovis](../tests/freight-06-time-clovis), [freight-06-time-waynoka](../tests/freight-06-time-waynoka), [freight-06-time-bluefield](../tests/freight-06-time-bluefield) | one line only: no other routes, and the choice of the track is left out | whole paper |

## Freight rail: track or gate

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Bohlin, Gestrelius, Dahms, Mihalák, Flier (2016)](https://doi.org/10.1287/trsc.2014.0580), Optimization methods for multistage freight train formation, *Transportation Science* | F09 | Which track of a classification yard builds which outbound train, with cars that wait on a mixed track. | no test yet | no classification yard yet | abstract |
| [Zhang, Zhao, D’Ariano, Zhang, Feng et al. (2024)](https://doi.org/10.1016/j.trb.2024.103087), An iterative method for integrated hump sequencing, train makeup, and classification track assignment in railway shunting yard, *Transportation Research Part B* | F09 | The order over the hump, the trains and the tracks, one after the other until they fit together. | no test yet | no classification yard yet | only the title: who reads it? |

## Freight rail: vehicles

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Ahuja, Liu, Orlin, Sharma, Shughart (2005)](https://doi.org/10.1287/trsc.1050.0115), Solving real-life locomotive-scheduling problems, *Transportation Science* | F15 | Enough locomotives of the right kinds for every train of a week. | no test yet | no locomotives yet | abstract |

## Freight rail: control

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Kraay, Harker (1995)](https://doi.org/10.1016/0191-2615%2894%2900034-w), Real-time scheduling of freight railroads, *Transportation Research Part B* | F18 | Times for trains at the ends of each line, between the monthly plan and the dispatcher. | no test yet | no dispatching yet | abstract |

## Freight rail: drivers and crews

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Balakrishnan, Kuo, Si (2016)](https://doi.org/10.1287/trsc.2016.0707), Real-time decision support for crew assignment in double-ended districts for U.S. freight railways, *Transportation Science* | F22 | Which crew takes which train between two terminals, and when a crew rides home as a passenger. | no test yet | crews that ride as passengers | abstract |
| [Rählmann, Wagener, Thonemann (2021)](https://doi.org/10.1287/trsc.2021.1073), Robust tactical crew scheduling under uncertain demand, *Transportation Science* | F23 | Duties that are told weeks ahead, while freight trains are still cancelled and added. | no test yet | uncertain trains | abstract |

## Air: who travels

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Evans, Schäfer (2014)](https://doi.org/10.1016/j.tranpol.2014.02.013), Simulating airline operational responses to airport capacity constraints, *Transport Policy* | A03, A07 | What airlines change in their flights when an airport is full. | no test yet | what others do in answer to a plan | only the title: who reads it? |

## Air: timetable

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Pita, Barnhart, Antunes (2012)](https://doi.org/10.1287/trsc.1120.0442), Integrated flight scheduling and fleet assignment under airport congestion, *Transportation Science* | A07, A15 | Times of flights and types of planes together, with a price on delay. | no test yet | no flight schedule yet | abstract |
| [Birolini, Jacquillat, Schmedeman, Ribeiro (2022)](https://doi.org/10.1287/trsc.2022.1165), Passenger-centric slot allocation at schedule-coordinated airports, *Transportation Science* | A05 | Give out the times at a full airport so that passengers get good connections, not only flights small shifts. | no test yet | connections of passengers | abstract |

## Air: track or gate

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Bouras, Ghaleb, Suryahatmaja, Salem (2014)](https://doi.org/10.1155/2014/923859), The airport gate assignment problem: a survey, *The Scientific World Journal* | A09 | What planes, passengers and the airport each want from a plan of the gates. | [airport-gates-san-francisco](../tests/airport-gates-san-francisco) | walking of passengers, size of planes | abstract |
| [Jiang, Hu, Liu, Zhang (2022)](https://doi.org/10.1080/21680566.2022.2056542), Optimization of multi-objective airport gate assignment problem: considering fairness between airlines, *Transportmetrica B* | A09 | Short ways for planes and passengers, and no airline that always gets the far gates. | no test yet | fairness | abstract |
| [Kim, Goo, Roh, Lee, Lee (2023)](https://doi.org/10.1016/j.trb.2022.12.005), A branch-and-price approach for airport gate assignment problem with chance constraints, *Transportation Research Part B* | A09 | Gates that hold with a given chance although planes are late. | [airport-gates-san-francisco](../tests/airport-gates-san-francisco) | `grade.py late` shows how a plan stood the real delays of the day; no test sets a chance | only the title: who reads it? |

## Air: vehicles

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Barnhart, Boland, Clarke, Johnson, Nemhauser et al. (1998)](https://doi.org/10.1287/trsc.32.3.208), Flight string models for aircraft fleeting and routing, *Transportation Science* | A15 | Which type and which plane flies which chain of flights, so that maintenance comes in time. | no test yet | no plane has a route yet | abstract |
| [Lan, Clarke, Barnhart (2006)](https://doi.org/10.1287/trsc.1050.0134), Planning for robust airline operations: optimizing aircraft routings and flight departure times to minimize passenger disruptions, *Transportation Science* | A15, A07 | Choose routes and move departures a little, so that a delay does not travel on. | no test yet | delays that travel from flight to flight | abstract |
| [Gao, Johnson, Smith (2009)](https://doi.org/10.1287/trsc.1080.0257), Integrated airline fleet and crew robust planning, *Transportation Science* | A15, A23 | Types of planes that also suit the crews and the day itself. | no test yet | planes and crews in one plan | abstract |

## Air: control

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Jacquillat, Odoni (2015)](https://doi.org/10.1287/opre.2015.1428), An integrated scheduling and operations approach to airport congestion mitigation, *Operations Research* | A17, A05 | The times of the flights and the use of the runways on the day, decided together. | no test yet | runways; the plan and the day itself in one test | abstract |
| [Diao, Chen (2018)](https://doi.org/10.1016/j.tre.2017.12.002), A sequence model for air traffic flow management rerouting problem, *Transportation Research Part E* | A19 | Flights that wait or take another way when airspace is full. | no test yet | no airspace yet | only the title: who reads it? |

## Air: drivers and crews

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Cordeau, Stojković, Soumis, Desrosiers (2001)](https://doi.org/10.1287/trsc.35.4.375.10432), Benders decomposition for simultaneous aircraft routing and crew scheduling, *Transportation Science* | A23, A15 | Planes and crews together, because a crew that stays on its plane needs less time. | no test yet | no test joins vehicles and drivers | abstract |
| [Saddoune, Desaulniers, Elhallaoui, Soumis (2012)](https://doi.org/10.1287/trsc.1110.0379), Integrated airline crew pairing and crew assignment by dynamic constraint aggregation, *Transportation Science* | A23 | Trips of crews and the month of each person in one step. | no test yet | more than one day | abstract |
| [Wen, Sun, Sun, Yue (2021)](https://doi.org/10.1016/j.tre.2021.102304), Airline crew scheduling: models and algorithms, *Transportation Research Part E* | A23 | An overview of models for airline crews. | no test yet | no airline crew yet | only the title: who reads it? |

## Road: control

| Paper | Squares | Asks | Here | Still missing | Read |
| --- | --- | --- | --- | --- | --- |
| [Sen, Head (1997)](https://doi.org/10.1287/trsc.31.1.5), Controlled optimization of phases at an intersection, *Transportation Science* | C17 | Phases of a light in any order and length, by dynamic programming, for waiting, stops or queues. | [road-17-control-rural-us60](../tests/road-17-control-rural-us60), [road-17-control-mill-us60](../tests/road-17-control-mill-us60), [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | stops | abstract |
| [Lo (2001)](https://doi.org/10.1287/trsc.35.2.148.10136), A cell-based traffic control formulation: strategies and benefits of dynamic timing plans, *Transportation Science* | C17, C19 | Lights that fit streets with too many cars, where a queue takes room and moves in waves. | [road-17-control-rural-us60](../tests/road-17-control-rural-us60), [road-17-control-mill-us60](../tests/road-17-control-mill-us60), [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | length of a queue; several lights | abstract |
| [Lin, Wang (2004)](https://doi.org/10.1109/tits.2004.838217), An enhanced 0-1 mixed-integer LP formulation for traffic signal control, *IEEE Transactions on Intelligent Transportation Systems* | C17, C19 | A mixed-integer model of lights that also knows stops, cycles and lost time, and does not hold cars back without a reason. | [road-17-control-rural-us60](../tests/road-17-control-rural-us60), [road-17-control-mill-us60](../tests/road-17-control-mill-us60), [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | stops, lost time at the start of green | abstract |
| [Varaiya (2013)](https://doi.org/10.1016/j.trc.2013.08.014), Max pressure control of a network of signalized intersections, *Transportation Research Part C* | C19, C17 | A rule for every light of a network that only looks at the queues around it. | [road-17-control-rural-us60](../tests/road-17-control-rural-us60), [road-17-control-mill-us60](../tests/road-17-control-mill-us60), [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | a network of lights | only the title: who reads it? |
| [Li, Mirchandani, Zhou (2015)](https://doi.org/10.1016/j.trb.2015.08.011), Solving simultaneous route guidance and traffic signal optimization problem using space-phase-time hypernetwork, *Transportation Research Part B* | C17, C19 | A light plan as a path through phase and time, together with the ways of the cars. | [road-17-control-rural-us60](../tests/road-17-control-rural-us60), [road-17-control-mill-us60](../tests/road-17-control-mill-us60), [road-17-control-rural-southern](../tests/road-17-control-rural-southern) | the ways of the cars | only the title: who reads it? |

## Questions without a paper in this list

- on demand: who travels, timetable, track or gate, control, drivers and crews
- trucks: who travels, timetable, track or gate, vehicles, control, drivers and crews
- sea: who travels, timetable, track or gate, vehicles, control, drivers and crews
- between modes: who travels, timetable, track or gate, vehicles, control, drivers and crews
- robots: who travels, timetable, track or gate, vehicles, control, drivers and crews
- road: who travels, timetable, track or gate, vehicles, drivers and crews

There are papers on many of these. Nobody has added them yet.

This page is written from [papers.json](papers.json).
