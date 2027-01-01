# How to take part

Everybody can. You can **contribute** a plan, a program, a test or a paper, **evaluate** what is here by running it again, and **comment** on anything. You need no membership and no permission, and for most of it not even Git.

## With a form, in two minutes

Each form is an issue on this page. You fill in a few lines, that is all.

| You want to | Form | What happens then |
| --- | --- | --- |
| hand in a plan | [paste the table](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=1-plan.yml) | a program grades it within a few minutes and answers under your issue: legal or not, its value, how far it is from the best. Edit your issue and it grades again |
| say that you ran a result again | [name, value, machine](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=2-again.yml) | your name and your value go into the file of that result, also if the value is another one |
| comment | [one remark is enough](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=3-comment.yml) | we answer in public: changed, or not changed and why. It goes into [CHANGELOG.md](CHANGELOG.md) with your name, if you like |
| add a paper | [DOI and one sentence](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=4-paper.yml) | it goes into [PAPERS.md](PAPERS.md). If our tests do not ask yet what the paper asks, that is the start of a new test |
| propose a test | [place, question, data](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=5-test.yml) | we find the square of the map together and say what is missing |
| show that the judge is wrong | [the smallest file that shows it](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=6-judge.yml) | this comes before everything else |

## With a pull request

Fork the repository, add your files, run two commands, open a pull request:

```bash
python grade.py build      # writes the pages, the catalog and the table of results again
python grade.py check      # must say "all good"; the same check runs on your pull request
```

You need Python 3.9 or later. Only the example solvers need packages.

### Evaluate: run it again (15 minutes)

```bash
python replicate.py --quick                                                    # every stored plan and every proof is counted again; 1 minute
python replicate.py --install --only metro-23                                  # solve one test again with every open program
python grade.py again metro-23-driver-network--whole-days my_plan.csv by="Name, place"
```

The last line puts your name, the date and your value into the file of that result. A second name behind a value is worth more than a new program: it is what turns a claim into a fact.

### A result (an hour)

Any method counts: a solver, a new search, a dynamic program, an AI model, a spreadsheet.

```bash
python grade.py save TEST answer.csv SHORT-NAME by="Name, place" kind=heuristic method="what it does" program=my_program program_version=1 code=https://... seconds=60 threads=4 ended="time limit"
```

This writes `results/TEST--SHORT-NAME.json` and keeps the answer next to it. `kind` is one of: solver, heuristic, exact method, learned method, ai model, by hand. [The schema](schemas/result.schema.json) says what each entry means.

- **Time.** Give the wall-clock seconds, the threads and the processor. `cpu_mark` (the PassMark single-thread number) helps to compare machines.
- **One setting for all tests**, or say in `note` that you changed it from test to test.
- **A lower bound** goes into `lower_bound`: the page then calls it "reported". To have it called "checked", add evidence with `proof=FILE`. Five forms are accepted: `row,price` for the rows of the model file, `minute,price` for the tunnel and the gates, `run,price` for whole days of drivers, a proof by cases as in `solvers/van_proof.py`, or, for a small traffic light, a request that the judge walks through all plans itself, as in `solvers/phase_time_walk.py`. `python grade.py bound TEST FILE` shows what it proves.
- **A learned method**: also `training="how many days, which seeds, how long"`. Seeds below 900,000 are open for training. For a comparison, use days from 900,000 on and say which.
- **An AI model**: also `tries=3` and `saw_simple_answer=true` or `false`. It must not have seen the folders `results`, `models`, `solvers`, `learning` or `judge`.
- **A commercial solver**: we publish what its makers or licensed users hand in, and we grade it like everything else.

A worse value than the best is welcome if the method is new, faster, simpler, or can do something the others cannot. Say what. Two plans of the same value can still differ: `python grade.py late TEST answer.csv` shows how a plan stands late trains, buses or planes.

### A program (an afternoon)

Put it into `solvers`. It is called as `python my_program.py TEST_FOLDER ANSWER.csv SECONDS`, reads `test.json` and the tables, and writes the answer before the time is over. If it also writes `prices.csv` or `proof.json.gz` next to the answer, both sides are graded. A short Python file may start a program in C++ or any other language.

### A new test (a week)

**The same question for another city or day.** `python grade.py copy TEST new-name` makes the folder. Replace the tables, change the text and the numbers in `test.json`, make a simple answer, and run `python grade.py build`. No code is needed. Put your name into `by`.

**A new question.** Add one function to `judge/kinds.py`, and to `models/write.py` if it fits a mathematical program. Please [propose it](https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark/issues/new?template=5-test.yml) first. [PAPERS.md](PAPERS.md) shows what the field asks and no test asks yet: timetables for riders who are left behind in a whole network, for example, have papers and no test.

We ask for five things:

1. The data are real, and `sources` says where they come from and on what terms. Whatever is chosen or made up is listed.
2. The question fits one sentence, and every rule can be read in only one way.
3. There is a simple legal answer.
4. At least one paper on the question, in `papers` and in [papers.json](papers.json).
5. No names or addresses of private persons.

## Who decides?

- **A program decides about values.** It counts them from the data. Nobody's word is needed, also not ours.
- **People decide about questions**: is this rule fair, is this test worth keeping? That talk is public, in the issue. If we disagree, both views stand on the page of the test.
- **We do not rank solver makers.** We show which test is easy or hard, and for whom.
- **A test changes only with a new version.** When a table, a number or a rule changes, results for the old version stay on the page with their version and are not compared with new ones.
- **A test retires** when every open solver closes it in a second and nobody learns from it any more. It stays here for students, and its number is never given out again.
- **Your name stays with your work**: [PEOPLE.md](PEOPLE.md) is counted from the files. If you use a test in a paper, cite the test, its version and the papers it stands on.
