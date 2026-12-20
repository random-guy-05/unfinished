"""Validate the released website against the saved review snapshot, offline."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main():
    directory = read("data/directory/directory.json")
    site = read("site/data.json")
    candidates = read("site/grants.json")
    reviews = site["orphans"]
    meta = directory["meta"]
    if len(reviews) != meta["read_by_hand"] or len(reviews) != len(directory["grants"]):
        raise ValueError("Published and reviewed grant counts differ")
    for row, source in zip(reviews, directory["grants"]):
        for key in ("id", "code", "title", "left", "why", "can"):
            if row[key] != source["verdict" if key == "can" else key]:
                raise ValueError(f"Review mismatch for {source['id']} in {key}")
    counts = Counter(row["can"] for row in reviews)
    if counts != {"Yes": meta["yes"], "Partly": meta["partly"],
                  "No": len(reviews) - meta["meets"]}:
        raise ValueError(f"Unexpected feasibility distribution: {counts}")
    ids = {row["id"] for row in candidates}
    if len(ids) != len(candidates) or site["chosen"]["id"] not in ids:
        raise ValueError("Duplicate candidate or missing case study")
    print(f"Verified {len(reviews):,} reviews and {len(ids):,} distinct candidates.")


if __name__ == "__main__":
    main()
