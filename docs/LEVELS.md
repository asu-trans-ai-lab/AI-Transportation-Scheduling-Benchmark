# How hard is a problem? Four levels, and the open data of everybody

A problem is not hard because it looks hard. It is hard if something is left between the best plan and the lower bound: the **gap** = (plan - lower bound) / plan.

| Level | What it means | Here | From others |
| --- | --- | --- | --- |
| **1. Door** | an open solver finds the best plan and proves it within a minute | about half of the 99: all gates, buses, ferries and train sets, where the linear program alone gives the best value, and the tunnel, yard tracks, vans, holding trains, drivers at one station | the small cases of most libraries |
| **2. Workbench** | the right form of the model closes it within minutes | [a crowded line](../tests/metro-06-time-line), [train crews](../tests/rail-23-crew-boston), [whole days of drivers](../tests/metro-23-driver-network), [blocks of freight cars](../tests/freight-03-blocks-ras2026-large), [trains on ten real lines](../tests/freight-06-time-pittsburg) (from a tenth of a second to 70 minutes), crews and drivers of 14 networks, most of the 17 lights | Solomon's routes with 100 customers; most cases of DISPLIB |
| **3. Frontier** | plans and lower bounds exist, a gap stays | three lights with more cars than the crossing can take for some time: [Rural at Southern](../tests/road-17-control-rural-southern) 19.3%, [Scottsdale at Loop 202](../tests/road-17-control-scottsdale-202) 29.2%, [Broadway at Rural](../tests/road-17-control-broadway-rural) 30.0%; crews and drivers of 12 networks, 0.7% to 3.8%; [the freight cars of the West](../tests/freight-03-blocks-west), 3.1%; two lines with many trains at once: [Knoxville to Birmingham](../tests/freight-06-time-crescent) 17.6% and [a whole day from Belen to Clovis](../tests/freight-06-time-clovis-day) 86.7% | repeating timetables of PESPlib: 32% to 50%; dispatching on the RAS 2012 network: 33.9% with 40 trains |
| **4. Integrated** | several decisions at once, often without any lower bound | none yet | ROADEF 2014, everything that happens to trains in a terminal; TimPassLib, a timetable together with the routes of its riders |

A second constraint makes a problem hard. Buses that only have to run every trip once are a network, and the linear program solves them at any size. Give each driver a longest day, or each section of a track room for one train, and a gap opens: [what makes a problem hard](../README.md#what-makes-a-problem-hard).

## Open data sets of others, mode by mode

We do not copy them. The links lead to their owners, who keep their own best values. An empty cell means that we have not checked the state of the results.

| Mode | Data set | Holds | What is known |
| --- | --- | --- | --- |
| Trucks | [Solomon 1987](https://doi.org/10.1287/opre.35.2.254) and its larger followers | 56 cases with 100 customers and time windows | all solved, and 51 of 60 with 200 customers: [Pecin et al. 2017](https://doi.org/10.1287/ijoc.2016.0744) |
| | [CVRPLIB](https://galgos.inf.puc-rio.br/cvrplib/), [Uchoa et al. 2017](https://doi.org/10.1016/j.ejor.2016.08.012) | routes with limited trucks, up to 1,000 customers | best routes kept by the library |
| Shared rides | [Cordeau and Laporte 2003](https://doi.org/10.1016/s0191-2615%2802%2900045-0) | riders who call for a van | |
| Rail, timetable | [PESPlib](https://timpasslib.aalto.fi/pesplib.html), [Goerigk and Schöbel 2013](https://doi.org/10.1016/j.cor.2012.08.018) | 22 repeating timetables | gap 32% on R1L1, 50% on R4L4 |
| | [TimPassLib](https://timpasslib.aalto.fi), [Schiewe et al. 2023](https://doi.org/10.1007/s43069-023-00244-1) | timetable and routes of riders | |
| Rail, dispatching | [DISPLIB](https://displib.github.io/) | 112 cases | 70 proven in short time: [Stärk et al. 2026](https://doi.org/10.4230/oasics.atmos.2026.6) |
| | RAS 2012, in [Meng and Zhou 2014](https://doi.org/10.1016/j.trb.2014.05.005) | 85 cells, up to 40 trains | gap 33.9% |
| | [Flatland](https://doi.org/10.48550/arxiv.2012.05893) | trains on a grid, for learning | |
| Rail, crews | [van Rossum 2026](https://doi.org/10.1016/j.cor.2026.107776) | 100 cases | average gaps from 0.03% to 0.89% |
| | [OR-Library](https://doi.org/10.1057/jors.1990.166), [Caprara et al. 1999](https://doi.org/10.1287/opre.47.5.730) | crew days of Italian railways, up to a million columns | |
| Rail, terminal | [ROADEF 2014](https://doi.org/10.1007/s10479-018-3066-x) | what happens to a train between arrival and departure | |
| Rail, freight | [INFORMS RAS 2026](https://github.com/asu-trans-ai-lab/RAS2026-PSC) | 47,193 places, 1,477 yards | blocks of cars in four cut-outs and twelve lines with made-up trains are here; most are closed |
| Air | [flights of the United States](https://www.transtats.bts.gov) | every flight, with its aircraft | |
| | [Beasley et al. 2000](https://doi.org/10.1287/trsc.34.2.180.12302), landings; [Kasirzadeh et al. 2015](https://doi.org/10.1007/s13676-015-0080-x), crews | | |
| Sea | [Brouer et al. 2013](https://doi.org/10.1287/trsc.2013.0471) | networks of container lines | |
| Robots | [Stern et al. 2019](https://doi.org/10.1609/socs.v10i1.18510) | many paths on a grid | |
| All kinds of models | [MIPLIB](https://miplib.zib.de/), [Hans Mittelmann's benchmarks](https://plato.asu.edu/bench.html) | mixed-integer programs; comparisons of solvers | |

## Passenger railways

Public timetables are enough for two questions. The same program answers them for any railway:

```bash
python grade.py crews my_feed.zip my-railway                  # how few crews can run a day, if all are home again in time?
python grade.py week my_feed.zip                              # how few train sets does a whole railway need, week after week?
```

| Railway, one Wednesday in January 2027 | Trains | Simple plan | Best plan | Lower bound |
| --- | --- | --- | --- | --- |
| Boston, commuter rail: [the test](../tests/rail-23-crew-boston) | 558 | 129 | 98 | 98 |
| Chicago, Metra | 655 | 210 | 157 | 157 |
| Philadelphia, SEPTA regional rail | 632 | 151 | 108 | 107 |
| Amtrak, trains of up to five hours | 159 | 88 | 86 | 86 |

Trains that no legal day can hold are left out: 2, 23, 2 and 35. The rule of work is short: at most 12 hours, or 16 with a rest of 4 hours at home, after 49 CFR 228.405. All of Amtrak, 2,205 trains a week on 46 lines, needs at least 210 train sets if each set stays on its line and turns in an hour.

Only the timetable of Boston is in this repository, because its terms allow it. For the others take the feed from its owner; Amtrak's feed states no terms, so we give the commands and the numbers and not the table. Some trains of its feed show times that are a day late from Vancouver, Washington, on; the program corrects them and says so.

Do you know a data set that is missing, or a better value? [Tell us](https://github.com/asu-trans-ai-lab/SchedulingNet/issues/new?template=3-comment.yml).
