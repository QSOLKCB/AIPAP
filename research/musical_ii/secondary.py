"""Follow-up after the attack profile abstained on every development pair."""
import argparse
from pathlib import Path

from .dense import NAME, dense_block
from .development import inputs
from .metrics import summarize
from .records import encode, write
from .search import OFFSETS


def study(folder):
    sources, songs, ids = inputs(folder)
    grid = dense_block(sources, songs, OFFSETS)
    report = {}
    for offset, queries in grid.items():
        trials = [dict(source=q, scores={k: dict(dense=s) for k, s in row["scores"].items()})
                  for q, row in queries.items()]
        report[offset] = summarize(trials, ["dense"])
    return dict(profile=NAME, scope="exploratory follow-up", inputs=ids,
                grid=grid, descriptive=report)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("originals", type=Path)
    parser.add_argument("new_file", type=Path)
    args = parser.parse_args()
    write(args.new_file, encode(study(args.originals.resolve())))
