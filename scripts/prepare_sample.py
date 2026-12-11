"""Sample complete trajectories; never sample individual rows."""

import argparse
import zipfile
from pathlib import Path

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="a.csv or a zip containing a.csv")
    parser.add_argument("--output", default="data/sample_little.csv")
    args = parser.parse_args()
    if zipfile.is_zipfile(args.input):
        with zipfile.ZipFile(args.input) as archive, archive.open("a.csv") as source:
            data = pd.read_csv(source, low_memory=False)
    else:
        data = pd.read_csv(args.input, low_memory=False)
    keys = ["ship", "record"]
    groups = data.groupby(keys).sure_tral.agg(["max", "size", "min"]).reset_index()
    if (groups["max"] != groups["min"]).any():
        raise ValueError("Mixed trajectory labels")
    pos, neg = groups[groups["max"] == 1], groups[groups["max"] == 0]
    chosen = pd.concat(
        [
            pos.sample(min(160, len(pos)), random_state=42),
            neg.sample(min(1600, len(neg)), random_state=42),
        ]
    )
    sample = data.merge(chosen[keys], on=keys, how="inner")
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(output, index=False)
    print(f"{len(sample)} rows, {len(chosen)} complete trajectories")


if __name__ == "__main__":
    main()
