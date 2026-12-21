"""Rebuild the broader candidate list from the original NIH export and scored grants."""

import json
import math
from pathlib import Path

import pandas as pd

raw = pd.read_csv("data/nih-grants-all.csv")


def optional_amount(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else float(x)


grants = pd.read_pickle("data/scored.pkl")
unique_grants = raw.drop_duplicates("Award ID").set_index("Award ID")
description = (
    unique_grants["Grant Title"].fillna("")
    + " "
    + unique_grants["Grant Abstract"].fillna("")
).str.lower()
cardiac_mentions = description.str.count(
    r"\b(?:heart|cardiac|cardio\w*|cardiomyocyte\w*|myocard\w*|coronary|arrhythm\w*|atrial|ventricul\w*|cardiomyopath\w*)\b"
)
cardio = (cardiac_mentions >= 3) | unique_grants["Spending Categories"].fillna(
    ""
).str.contains("Cardiovascular|Heart Disease")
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
