"""An example to start from: it hands in the simple answer. Replace the marked part with your own method.

    python grade.py solver example_solver.py --seconds 60
"""
import shutil
import sys
from pathlib import Path

folder, answer, seconds = Path(sys.argv[1]), Path(sys.argv[2]), float(sys.argv[3])

# your method: read README.md, rules.json and the tables in `folder`, stop within `seconds`, write `answer`
shutil.copy(folder / "simple.csv", answer)
