# Neighbors: other kinds of problems, and where their files are

This benchmark is about scheduling in transportation. It does not collect every kind of optimization problem. But scheduling touches almost every kind, so here is the way from each kind to a question of ours, and to the collections of others.

The kinds are the sections of [Hans Mittelmann's benchmarks for optimization software](https://plato.asu.edu/bench.html) at Arizona State University.

| Kind of program | A transportation question of this kind | Here |
| --- | --- | --- |
| Mixed-integer linear | gates, trains into a tunnel, trains on yard tracks, vans, traffic lights, blocks of freight cars | 10 model files, all also as GAMS source |
| Mixed-integer linear, no solution exists | "Are 28 gates enough for this day?" They are not | the gates file with one bound changed |
| Linear, network | holding trains, drivers at a terminal | 2 model files |
| Linear, feasible or optimal | the same files without the whole-number condition | 10 model files |
| Traveling salesman and vehicle routing | one delivery route; vans with a longest ride | vans; routes are planned |
| Convex quadratic, whole numbers | holding trains: the waiting grows with the square of the gap | written as a shortest path today |
| Quadratic with 0 and 1 | gates for passengers who change planes: a cost for each pair of flights | idea |
| Second-order cone, semidefinite | plans that hold with a given chance; bounds for the pairs above | idea |
| Nonlinear, with or without whole numbers | speed, time and energy of a train or a plane | idea |
| Equilibrium constraints | fares and tolls to which travelers react | idea |

## Collections and their files

By mode and by difficulty they are in [LEVELS.md](LEVELS.md). Here is what their files look like:

| Collection | Holds | Files |
| --- | --- | --- |
| [MIPLIB](https://miplib.zib.de/) | mixed-integer linear programs of all fields | MPS, best solutions |
| [COPS](https://www.mcs.anl.gov/~more/cops/), Argonne National Laboratory | nonlinear programs from engineering | AMPL models |
| [CVRPLIB](https://galgos.inf.puc-rio.br/cvrplib/) | vehicle routing | its own text format, best routes, a checker |
| [DISPLIB](https://displib.github.io/) | train dispatching | JSON, a checker |
| [Distributional MIPLIB](https://sites.google.com/usc.edu/distributional-miplib) | families of similar programs for learned methods | programs, divided into training and test sets |
| [TransMAP](http://47.82.152.206/TransMAP/scheduling-network) | a map of transportation research: papers, their questions and methods | a web page |
| [INFORMS RAS 2026](https://github.com/asu-trans-ai-lab/RAS2026-PSC) | railroad blocking | CSV in GMNS form, JSON, a checker |

## Other fields that schedule

Transportation is the core of this benchmark. Power plants, computers and messages are scheduled too, and the same kind of program fits them after a change of names. They stand around the core: a translation and a link to their own open data, no tests here yet.

| | Power | Computing | Communication |
| --- | --- | --- | --- |
| What gets a schedule | a power plant: on or off, and how much | a job | a message, or a contact between a spacecraft and an antenna |
| What all share | the demand of each hour | the processors | one message at a time on a link |
| Its twin here | a vehicle and its day | a plane at a gate | a train on a single track |
| Prices in its own literature | [Muckstadt and Koenig 1977](https://doi.org/10.1287/opre.25.3.387), [Bertsekas et al. 1983](https://doi.org/10.1109/tac.1983.1103136) | [Van den Akker et al. 1999](https://doi.org/10.1287/opre.47.6.862) | [Kelly et al. 1998](https://doi.org/10.1057/palgrave.jors.2600523), [Björklund et al. 2003](https://doi.org/10.1109/infcom.2003.1208919) |
| Open data | [PGLIB-UC](https://github.com/power-grid-lib/pglib-uc) | [Alibaba cluster traces](https://github.com/alibaba/clusterdata) | [SatNet](https://github.com/edwinytgoh/satnet) |

A link from here to a collection, or from a collection to a test, is welcome: open an issue.
