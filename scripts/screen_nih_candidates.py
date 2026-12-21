import pandas as pd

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
grants["wet_only"] = grants["Activity Code"].str.match(r"^(T|F|K|R25|R13|D43)")
candidates = grants[
    ((grants.cardiac > 0) | (grants.dev > 0)) & (grants.omics > 0) & (~grants.wet_only)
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
