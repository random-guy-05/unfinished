import pandas as pd
from grant_cohort import EXCLUDED_ACTIVITIES

grants = pd.read_csv("data/nih-grants-all.csv")
grants = grants[grants["Current Status"] == "Disrupted"].copy()
description = (
    grants["Grant Title"].fillna("")
    + " "
    + grants["Grant Abstract"].fillna("")
    + " "
    + grants["Public Health Relevance"].fillna("")
).str.lower()
topics = {
    "cardiac": r"\b(heart|cardiac|cardiomyocyte|cardio\w*|congenital heart|hlhs|myocard\w*|valve)\b",
    "dev": r"\b(embryo\w*|developmental biology|organogenesis|morphogenesis|congenital|birth defect\w*|fetal|organoid\w*|gastrulation|neural crest)\b",
}
assays = {
    "omics": r"(single[- ]cell|scrna|snrna|rna[- ]seq|transcriptom\w*|spatial transcript\w*|multiome|atac[- ]seq|chip[- ]seq|genomic\w*|sequencing)"
}
for label, pattern in {**topics, **assays}.items():
    grants[label] = description.str.count(pattern)
excluded = grants["Activity Code"].str.match(EXCLUDED_ACTIVITIES)
candidates = grants[
    ((grants.cardiac > 0) | (grants.dev > 0)) & (grants.omics > 0) & (~excluded)
].copy()
candidates["score"] = (
    candidates.cardiac.clip(0, 5)
    + candidates.dev.clip(0, 5)
    + candidates.omics.clip(0, 5) * 2
)
candidates = candidates.sort_values("score", ascending=False)
print(len(grants), "disrupted;", len(candidates), "candidates")
columns = [
    "Award ID",
    "Activity Code",
    "Detailed Status",
    "Grant Title",
    "Project Start Date",
    "Funds Spent Before Disruption",
    "Institute",
    "Grantee Organization",
    "cardiac",
    "dev",
    "omics",
    "score",
]
candidates[
    columns + ["Most Recent Full Award Number", "Grant Abstract", "RePORTER"]
].to_csv("data/candidates.csv", index=False)
pd.set_option("display.width", 250, "display.max_colwidth", 70)
print(candidates[columns].head(40).to_string(index=False))
