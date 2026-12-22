"""Continue U01CA260513 Aim 3: does heart endothelium lose its KLF2/KLF4 protective program in acute, fatal COVID-19?
Unit = donor. Endothelial pseudobulk = log1p(mean CP10k over endothelial nuclei). Donors need >= 50 endothelial nuclei.
COVID autopsy cohorts: Delorey 2021 (Broad, GSE171668) and COVID Tissue Atlas heart (CZ Biohub, eLife 2023).
Comparators: healthy donor hearts (Reichart 2022; Heart Cell Atlas, Litvinukova 2020), GTEx postmortem hearts (Eraslan 2022),
dilated cardiomyopathy (Reichart 2022), one CZ Biohub control heart (Tabula Sapiens TS02)."""

from pathlib import Path

import numpy as np
import pandas as pd
import scanpy as sc
from scipy import sparse, stats

from endothelial_gene_sets import SETS, GENES, QUIESCENCE

DATA = Path(__file__).resolve().parents[1] / "data"
MIN_NUCLEI = 50


def donor_expression(atlas, donor_key):
    totals = np.asarray(atlas.X.sum(1)).ravel()
    genes = [gene for gene in GENES if gene in atlas.var_names]
    counts = atlas[:, genes].X
    counts = counts.toarray() if sparse.issparse(counts) else np.asarray(counts)
    frame = pd.DataFrame(counts / totals[:, None] * 1e4, columns=genes)
    frame["donor"] = atlas.obs[donor_key].astype(str).values
    groups = frame.groupby("donor")
    return np.log1p(groups.mean()), groups.size()


rows = []
# Delorey
d = sc.read_h5ad(DATA / "geo/delorey_heart_ec.h5ad")
expression, n = donor_expression(d, "donor")
expression["cohort"] = "COVID autopsy · Broad (Delorey 2021)"
expression["group"] = "COVID-19 autopsy"
expression["n_ec"] = n
rows.append(expression)
# CTA
o = pd.read_parquet(DATA / "census/cta_heart_obs.parquet")
X = pd.read_parquet(DATA / "census/cta_heart_genes_lognorm.parquet")
ec = o.cell_type_annotation == "endothelial"
e = np.expm1(X[ec.values])
e["donor"] = o.donorID[ec].astype(str).values
g = e.groupby("donor")
expression = np.log1p(g.mean())
st = o[ec].groupby("donorID", observed=True).disease_status.first().astype(str)
expression["group"] = expression.index.map(
    lambda x: "COVID-19 autopsy" if st[x] == "Cov19" else "Healthy donor"
)
expression["cohort"] = expression.index.map(
    lambda x: (
        "COVID autopsy · CZ Biohub (eLife 2023)"
        if st[x] == "Cov19"
        else "Healthy · CZ Biohub control (TS02)"
    )
)
expression["n_ec"] = g.size()
rows.append(expression)
# Census controls
for k, lab in [
    ("reichart", "Reichart 2022"),
    ("hca", "Heart Cell Atlas 2020"),
    ("gtex", "GTEx postmortem (Eraslan 2022)"),
]:
    a = sc.read_h5ad(DATA / f"census/ctrl_{k}_ec.h5ad")
    a.var_names_make_unique()
    a.obs_names_make_unique()
    a = a[a.obs.suspension_type == "nucleus"].copy()  # nuclei only, like the autopsy atlases
    for disease, samples in a.obs.groupby("disease", observed=True):
        if disease not in ("normal", "dilated cardiomyopathy"):
            continue
        expression, n = donor_expression(a[a.obs.disease == disease], "donor_id")
        expression["group"] = "Healthy donor" if disease == "normal" else "Dilated cardiomyopathy"
        if k == "gtex":
            expression["group"] = "Postmortem, no COVID"
        expression["cohort"] = (
            (("Healthy · " if disease == "normal" else "DCM · ") + lab)
            if k != "gtex"
            else "Postmortem · " + lab
        )
        expression["n_ec"] = n
        assays = samples.groupby("donor_id", observed=True).assay.agg(
            lambda s: s.value_counts().index[0]
        )
        expression["assay"] = expression.index.map(assays)
        rows.append(expression)
donors = pd.concat(rows)
donors.index.name = "donor"
donors = donors[donors.n_ec >= MIN_NUCLEI].copy()
donors.loc[donors.cohort.str.contains("Delorey|CZ Biohub"), "assay"] = "10x 3' v3"
ref = donors[donors.cohort.isin(["Healthy · Reichart 2022", "Healthy · Heart Cell Atlas 2020"])]
for k, gs in SETS.items():
    gs = [x for x in gs if x in donors.columns]
    donors[k] = ((donors[gs] - ref[gs].mean()) / ref[gs].std().replace(0, 1)).mean(1)
QUIESCENCE_LABEL = "Flow/BMP quiescence (KLF2, ID1, ID3, KANK3, RGCC)"
donors[QUIESCENCE_LABEL] = ((donors[QUIESCENCE] - ref[QUIESCENCE].mean()) / ref[QUIESCENCE].std()).mean(
    1
)
# clinical: Delorey days symptoms->death etc; CTA hours test->death
metadata = pd.read_csv(DATA / "delorey_supp/donor_metadata.csv").set_index("Donor")
num = lambda s: pd.to_numeric(s, errors="coerce")
donors[["days_ill", "pmi_h", "imv_days", "prior_heart_dz", "age"]] = np.nan
delorey = donors.cohort.str.contains("Delorey")
donors.loc[delorey, "days_ill"] = num(
    donors.index[delorey].map(metadata["Number of days: Symptoms to death"])
)
donors.loc[delorey, "imv_days"] = num(donors.index[delorey].map(metadata["IMV"]))
donors.loc[delorey, "prior_heart_dz"] = num(
    donors.index[delorey].map(metadata["Pre-existing heart disease"])
)


def pmi(s):
    s = str(s)
    h = float(s.split("h")[0]) if "h" in s else np.nan
    m = float(s.split("h")[1].split("min")[0]) if "min" in s else 0
    return h + m / 60


donors.loc[delorey, "pmi_h"] = (
    donors.index[delorey]
    .map(metadata[[c for c in metadata.columns if c.startswith("Post-Mortem")][0]])
    .map(pmi)
)
biohub = donors.cohort.str.contains("CZ Biohub \\(eLife")
by_donor = o.groupby("donorID", observed=True)
hrs = by_donor.test_positive_hrs_before_death.first()
ages = by_donor.age.first()
donors.loc[biohub, "days_ill"] = donors.index[biohub].map(hrs) / 24.0
donors.loc[biohub, "age"] = donors.index[biohub].map(ages)
vir = pd.read_csv(DATA / "analysis/delorey_viral.csv", index_col=0)
donors.loc[delorey, "viral_per_million"] = donors.index[delorey].map(vir.viral_per_million)
donors.to_csv(DATA / "analysis/covid_heart_donors.csv")
print(donors.groupby("cohort").agg(donors=("n_ec", "size"), ec=("n_ec", "sum")))
print()
programs = list(SETS) + [QUIESCENCE_LABEL]
markers = ["KLF2", "KLF4", "NOS3", "THBD", "ID1", "ID3", "KANK3", "RGCC"]


def adjust_bh(values):
    p = np.asarray(values, float)
    order = np.argsort(p)
    scaled = p[order] * len(p) / np.arange(1, len(p) + 1)
    adjusted = np.empty_like(p)
    adjusted[order] = np.minimum(np.minimum.accumulate(scaled[::-1])[::-1], 1)
    return adjusted


tests = []
COVID_COHORTS = ["COVID autopsy · Broad (Delorey 2021)", "COVID autopsy · CZ Biohub (eLife 2023)"]
COMPARATORS = [
    "Healthy · Reichart 2022",
    "Healthy · Heart Cell Atlas 2020",
    "DCM · Reichart 2022",
    "Postmortem · GTEx postmortem (Eraslan 2022)",
]
for cohort in COVID_COHORTS:
    cases = donors[donors.cohort == cohort]
    for comparator in COMPARATORS:
        controls = donors[donors.cohort == comparator]
        for feature in programs + markers:
            x, y = cases[feature], controls[feature]
            case_mean, control_mean = x.mean(), y.mean()
            tests.append(
                dict(
                    covid=cohort,
                    comparator=comparator,
                    var=feature,
                    n_covid=len(x),
                    n_cmp=len(y),
                    covid_mean=case_mean,
                    cmp_mean=control_mean,
                    diff=case_mean - control_mean,
                    p=stats.mannwhitneyu(x, y).pvalue if len(y) >= 3 else np.nan,
                )
            )
comparisons = pd.DataFrame(tests)
comparisons["p_bh"] = np.nan
for idx in (
    comparisons[comparisons["var"].isin(programs)].groupby(["covid", "comparator"]).groups.values()
):
    comparisons.loc[idx, "p_bh"] = adjust_bh(comparisons.loc[idx, "p"])
comparisons.to_csv(DATA / "analysis/covid_heart_tests.csv", index=False)
pd.set_option("display.width", 220)
print(
    comparisons[
        comparisons["var"].isin(
            [QUIESCENCE_LABEL, "KLF2", "ID1", "ID3", "KANK3", "RGCC", "KLF2/4 protective program"]
        )
    ]
    .round(4)
    .to_string(index=False)
)
print(donors.groupby("cohort")[markers + [QUIESCENCE_LABEL]].mean().round(2).T.to_string())
# within-COVID duration gradient (batch-free within cohort)
duration = []
for c in COVID_COHORTS:
    s = donors[(donors.cohort == c) & donors.days_ill.notna()]
    for v in programs + markers:
        r, p = stats.spearmanr(s.days_ill, s[v])
        duration.append(dict(cohort=c, var=v, n=len(s), rho=r, p=p))
# pooled: rank within cohort
s = donors[donors.cohort.isin(COVID_COHORTS) & donors.days_ill.notna()].copy()
ranks = s.groupby("cohort")[programs + markers + ["days_ill"]].rank(pct=True)
for v in programs + markers:
    r, p = stats.spearmanr(ranks["days_ill"], ranks[v])
    duration.append(dict(cohort="Both (ranked within cohort)", var=v, n=len(s), rho=r, p=p))
duration = pd.DataFrame(duration)
print()
print(duration.round(4).to_string(index=False))
duration.to_csv(DATA / "analysis/covid_heart_duration.csv", index=False)
# confounders in Delorey
s = donors[delorey]
print("\nDelorey confounders (Spearman with KLF2/4 program):")
for v in ["pmi_h", "imv_days", "viral_per_million", "n_ec", "days_ill"]:
    for y in ["KLF2", QUIESCENCE_LABEL]:
        q = s[[v, y]].dropna()
        print(v, y[:12], len(q), np.round(stats.spearmanr(q[v], q[y]), 3))
q = s.dropna(subset=["prior_heart_dz"])
print(
    "prior heart dz",
    q.groupby("prior_heart_dz")["KLF2/4 protective program"]
    .describe()[["count", "mean"]]
    .round(2)
    .to_dict(),
)
q = s[["days_ill", "pmi_h"]].dropna()
print("days_ill vs pmi", np.round(stats.spearmanr(q.days_ill, q.pmi_h), 3))
