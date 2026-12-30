"""python grade.py answer.csv    judge of this test; it needs the folder `judge` of the benchmark"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "judge"))
import metro                                                                       # noqa: E402


def grade(path):
    return metro.grade(17, path)


if __name__ == "__main__":
    print(*grade(sys.argv[1]))
