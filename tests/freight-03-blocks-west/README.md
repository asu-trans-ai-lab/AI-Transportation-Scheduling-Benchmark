# Freight cars that travel together, the western and central United States

*Number 9-F03-5-01. Freight rail, cargo, network; The western and central United States. Kind of model: network design. S2 cells: HEALY `8641442c`, ABILENE (BNSF) `87bcf094`, AMARILLO `87014ed4`, ARGO `549041cc` and 60 more in `test.json`*

Freight cars do not travel alone. A yard puts cars for the same direction into a block, and the block runs to another yard without being touched. There it arrives, or it is taken apart and its cars go into new blocks. A block needs enough cars to be worth a train. Sorting costs money and takes tracks. Here are 499 groups of cars, 368,290 in all, between 64 yards in the western and central United States. Which blocks should run, and which blocks does each group ride in?

## Rules

- A group of `group.csv` travels as a whole from its `origin` to its `destination`, in 1 block or in up to `most_blocks` blocks one after the other.
- It comes to no yard twice. All its miles together are at most `longest_detour` times the miles from origin to destination in `miles.csv`.
- A block from one yard to another needs at least `least_cars_short` cars below `short_miles` miles, `least_cars_long` cars above `long_miles` miles, and `least_cars_medium` cars in between.
- A yard builds at most `tracks` blocks. All cars that change blocks in a yard are at most `cars` of this yard.
- A group that is not in the answer stays behind and travels some other way.

| Number | Value | Unit | What it says |
| --- | --- | --- | --- |
| `longest_detour` | 1.3 | times | longest way of a group, compared with the shortest |
| `most_blocks` | 3 | blocks | most blocks that a group rides in, one after the other |
| `short_miles` | 100 | miles | a block below this is short |
| `long_miles` | 500 | miles | a block above this is long |
| `least_cars_short` | 350 | cars | fewest cars in a short block |
| `least_cars_medium` | 700 | cars | fewest cars in a medium block |
| `least_cars_long` | 1,050 | cars | fewest cars in a long block |
| `dollars_a_block` | 2,500 | dollars | cost of a block |
| `dollars_a_car_mile` | 1 | dollars | cost of a car for each extra mile |
| `dollars_a_car_mile_left_behind` | 4 | dollars | extra cost of a car that stays behind, for each mile of the shortest way |

## Tables

**`yard.csv`**, 64 rows: the yards

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `yard_id` | whole number |  | number of the yard in the RAS data |
| `name` | text |  | name of the yard |
| `lat` | number | degrees | latitude |
| `lon` | number | degrees | longitude |
| `tracks` | whole number | blocks | most blocks that the yard can build |
| `cars` | whole number | cars | most cars that can change blocks here in 70 days |
| `dollars_a_car` | whole number | dollars | cost of a car that changes blocks here |

**`group.csv`**, 499 rows: the cars to be moved in 70 days

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `group_id` | whole number |  | the group |
| `origin` | whole number |  | yard where it starts |
| `destination` | whole number |  | yard where it must go |
| `cars` | whole number | cars | cars in the group |

**`miles.csv`**, 4,032 rows: miles by rail between the yards

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `from_yard` | whole number |  | from |
| `to_yard` | whole number |  | to |
| `miles` | number | miles | shortest way by rail |

## Hand in

A CSV file with the header `group_id,step,from_yard,to_yard`, one row for each block that a group rides in:

| Column | Type | Unit | What it says |
| --- | --- | --- | --- |
| `group_id` | whole number |  | the group |
| `step` | whole number |  | 1 for its first block, 2 for the next, and so on |
| `from_yard` | whole number |  | the block starts here |
| `to_yard` | whole number |  | the block ends here |

**Value (smaller is better):** dollars above the car-miles that nobody can avoid: extra miles, sorting, blocks, and cars that stay behind.

`simple.csv` is an example. It shows the form of an answer and is no method that anybody uses. Its value is 683,013,966.8.

```bash
python grade.py freight-03-blocks-west answer.csv
```

For a solver: `python models/write.py freight-03-blocks-west` writes this test as a model file (MPS), `python models/gams_source.py freight-03-blocks-west` as complete GAMS source.

## What is real, what is not

- Real: the places of the yards, the rail network behind the miles, and the kind of rules.
- Chosen or made up: the cars are not the traffic of any railroad; the makers of the RAS data worked them out from public freight statistics.
- Chosen or made up: tracks, limits and costs of the yards are estimates of the makers of the RAS data.
- Chosen or made up: only merchandise between 64 yards that the data mark with the same company; all other traffic is left out.
- Chosen or made up: a group rides in at most 3 blocks: our rule, it keeps the model file small.
- Chosen or made up: miles are rounded to a tenth.

## Sources and terms

- Yards, cars, costs and rules: INFORMS RAS 2026 Problem Solving Competition, layer 2 (Peiheng Li and Xuesong Zhou). The network behind the miles comes in part from OpenStreetMap, (c) OpenStreetMap contributors. Terms: for research, education and the testing of algorithms, see DATA_PROVENANCE_AND_USE.md there; parts from OpenStreetMap: Open Database License 1.0, https://github.com/asu-trans-ai-lab/RAS2026-PSC.
- The freight statistics behind the cars: Freight Analysis Framework, Bureau of Transportation Statistics. Terms: public, https://www.bts.gov/faf/faf5.

## Papers on this question

- Barnhart, Jin, Vance (2000), Railroad blocking: a network design application, Operations Research, [10.1287/opre.48.4.603.12416](https://doi.org/10.1287/opre.48.4.603.12416)
- Ahuja, Jha, Liu (2007), Solving real-life railroad blocking problems, Interfaces, [10.1287/inte.1070.0295](https://doi.org/10.1287/inte.1070.0295)

## A picture

[The best stored plan as a picture](../../pictures/freight-03-blocks-west.png). It shows an answer, so look at it after your own try.

The railway network comes from OpenStreetMap. We make no claim that it is accurate or complete. It is for the study of supply chains and planning methods; it is not operating data of any railroad and not for use in operations. This is a test of planning methods. It is not railroad operating data, and no railroad took part in it. The full competition has 6 railroads, 1,477 yards and 9 cases; get it from its own repository. Everything else in this folder: CC BY 4.0, Transportation+AI Lab, Arizona State University.

This page is written from `test.json`.
