"""Rebuild the broader candidate list from the original NIH export and scored grants."""

import json
import math
from pathlib import Path

import pandas as pd
from grant_cohort import classify_awards


def optional_amount(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else float(x)


grants = pd.read_pickle("data/scored.pkl")
cardio = classify_awards()["cardio"]
rows = [
    {
        "id": grant["Award ID"],
        "code": grant["Activity Code"],
        "title": grant["Grant Title"],
        "org": str(grant["Grantee Organization"]).title(),
        "left": optional_amount(grant["Funds Remaining Before Disruption"]),
        "orphan": bool(grant.orphaned),
        "cardio": bool(cardio.get(grant["Award ID"], False)),
        "pmid": None if pd.isna(grant.get("n_pmid")) else int(grant.n_pmid),
        "geo": None if pd.isna(grant.get("n_geo")) else int(grant.n_geo),
    }
    for _, grant in grants.iterrows()
]
Path("site/grants.json").write_text(
    "[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in rows) + "\n]"
)
print(len(rows), "candidates written to site/grants.json")
