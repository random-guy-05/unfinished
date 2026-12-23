"""Shared rules for the historical NIH grant export."""

import pandas as pd

EXCLUDED_ACTIVITIES = r"^(T|F|K|R25|R13|D43)"
CARDIAC_TERMS = (
    r"\b(?:heart|cardiac|cardio\w*|cardiomyocyte\w*|myocard\w*|coronary|"
    r"arrhythm\w*|atrial|ventricul\w*|cardiomyopath\w*)\b"
)


def disrupted_research(grants):
    return grants["Current Status"].eq("Disrupted") & ~grants["Activity Code"].str.match(
        EXCLUDED_ACTIVITIES, na=True
    )


def classify_awards(path="data/nih-grants-all.csv"):
    awards = pd.read_csv(path).drop_duplicates("Award ID").set_index("Award ID")
    description = (
        awards["Grant Title"].fillna("") + " " + awards["Grant Abstract"].fillna("")
    )
    category = awards["Spending Categories"].fillna("")
    awards["cardio"] = (
        description.str.lower().str.count(CARDIAC_TERMS) >= 3
    ) | category.str.contains("Cardiovascular|Heart Disease")
    return awards
