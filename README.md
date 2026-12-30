# AI Transportation Scheduling Benchmark

Scheduling tests from real transportation data, for AI models, solvers and students.

Each test is 1 folder. It holds the question on 1 page, small tables, a simple answer, and a judge. The judge needs only Python. It names the rule that an answer breaks, or it counts the value again from the data.

## Tests

| Test | Question | Mode | Size | Simple answer |
| --- | --- | --- | --- | --- |
| [airport-gates-san-francisco](tests/airport-gates-san-francisco) | How few gates for 1 airline and 1 day? | Air | 260 flights, 180 stays at a gate | 31,000 |

Smaller is better. The page of each test says what the value counts, what is real and what is chosen.

This is version 0.1, with 1 test.

## Use it

```bash
git clone https://github.com/asu-trans-ai-lab/AI-Transportation-Scheduling-Benchmark.git
cd AI-Transportation-Scheduling-Benchmark
python grade.py list
python grade.py simple                                          # does it work here?
python grade.py airport-gates-san-francisco my_answer.csv       # grade 1 answer
python grade.py solver my_solver.py --seconds 300               # run a program on every test
```

It needs Python 3.9 or later and no packages.

**An AI model.** Give it the files of 1 test folder, without `grade.py` and `index.html`. The `README.md` there is the task. Save the table that comes back as a CSV file and grade it.

**A program.** It is called as `python my_solver.py TEST_FOLDER ANSWER.csv SECONDS`, reads the tables and writes the answer. Start from `example_solver.py`.

**By hand.** Download the folder of the gates test and open its `index.html` in a browser. It draws the answer gate by gate and grades it.

## When you report a result

Say which model or program made it, on what date, with how many seconds, and on which try. Say if it had seen the answer of the simple method (`simple.csv`), which is in the folder.

## License

CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. Please give credit to the Transportation+AI Lab, Arizona State University. The license claims no right in the source records; the page of each test names their source.
