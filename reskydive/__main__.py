import sys

from .agent import run

if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit('usage: python3 -m reskydive "タスク"')
    print(run(" ".join(sys.argv[1:])))
