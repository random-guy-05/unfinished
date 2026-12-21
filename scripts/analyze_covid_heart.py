"""Continue U01CA260513 Aim 3: does heart endothelium lose its KLF2/KLF4 protective program in acute, fatal COVID-19?
Unit = donor. Endothelial pseudobulk = log1p(mean CP10k over endothelial nuclei). Donors need >= 50 endothelial nuclei.
COVID autopsy cohorts: Delorey 2021 (Broad, GSE171668) and COVID Tissue Atlas heart (CZ Biohub, eLife 2023).
Comparators: healthy donor hearts (Reichart 2022; Heart Cell Atlas, Litvinukova 2020), GTEx postmortem hearts (Eraslan 2022),
dilated cardiomyopathy (Reichart 2022), one CZ Biohub control heart (Tabula Sapiens TS02)."""

import os, sys, numpy as np, pandas as pd, scanpy as sc, scipy.sparse as sp, warnings
from scipy import stats

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from endothelial_gene_sets import SETS, GENES, QUIESCENCE

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN = 50


def pb_counts(a, key):
    tot = np.asarray(a.X.sum(1)).ravel()
    keep = [g for g in GENES if g in a.var_names]
    X = a[:, keep].X
    X = X.toarray() if sp.issparse(X) else np.asarray(X)
    cp = X / tot[:, None] * 1e4
    df = pd.DataFrame(cp, columns=keep)
    df["donor"] = a.obs[key].astype(str).values
    g = df.groupby("donor")
    return np.log1p(g.mean()), g.size()


rows = []
# Delorey
d = sc.read_h5ad(f"{W}/data/geo/delorey_heart_ec.h5ad")
lg, n = pb_counts(d, "donor")
lg["cohort"] = "COVID autopsy · Broad (Delorey 2021)"
lg["group"] = "COVID-19 autopsy"
lg["n_ec"] = n
rows.append(lg)
# CTA
o = pd.read_parquet(f"{W}/data/census/cta_heart_obs.parquet")
X = pd.read_parquet(f"{W}/data/census/cta_heart_genes_lognorm.parquet")
ec = o.cell_type_annotation == "endothelial"
e = np.expm1(X[ec.values])
e["donor"] = o.donorID[ec].astype(str).values
g = e.groupby("donor")
lg = np.log1p(g.mean())
st = o[ec].groupby("donorID", observed=True).disease_status.first().astype(str)
lg["group"] = lg.index.map(lambda x: "COVID-19 autopsy" if st[x] == "Cov19" else "Healthy donor")
lg["cohort"] = lg.index.map(
    lambda x: (
        "COVID autopsy · CZ Biohub (eLife 2023)"
        if st[x] == "Cov19"
        else "Healthy · CZ Biohub control (TS02)"
    )
)
lg["n_ec"] = g.size()
rows.append(lg)
# Census controls
for k, lab in [
    ("reichart", "Reichart 2022"),
    ("hca", "Heart Cell Atlas 2020"),
    ("gtex", "GTEx postmortem (Eraslan 2022)"),
]:
    a = sc.read_h5ad(f"{W}/data/census/ctrl_{k}_ec.h5ad")
    a.var_names_make_unique()
    a.obs_names_make_unique()
    a = a[a.obs.suspension_type == "nucleus"].copy()  # nuclei only, like the autopsy atlases
    for dis, da in a.obs.groupby("disease", observed=True):
        if dis not in ("normal", "dilated cardiomyopathy"):
            continue
        lg, n = pb_counts(a[a.obs.disease == dis], "donor_id")
        lg["group"] = "Healthy donor" if dis == "normal" else "Dilated cardiomyopathy"
        if k == "gtex":
            lg["group"] = "Postmortem, no COVID"
        lg["cohort"] = (
            (("Healthy · " if dis == "normal" else "DCM · ") + lab)
            if k != "gtex"
            else "Postmortem · " + lab
        )
        lg["n_ec"] = n
        asy = da.groupby("donor_id", observed=True).assay.agg(lambda s: s.value_counts().index[0])
        lg["assay"] = lg.index.map(asy)
        rows.append(lg)
P = pd.concat(rows)
P.index.name = "donor"
P = P[P.n_ec >= MIN].copy()
P.loc[P.cohort.str.contains("Delorey"), "assay"] = "10x 3' v3"
P.loc[P.cohort.str.contains("CZ Biohub"), "assay"] = "10x 3' v3"
ref = P[P.cohort.isin(["Healthy · Reichart 2022", "Healthy · Heart Cell Atlas 2020"])]
for k, gs in SETS.items():
    gs = [x for x in gs if x in P.columns]
    P[k] = ((P[gs] - ref[gs].mean()) / ref[gs].std().replace(0, 1)).mean(1)
QK = "Flow/BMP quiescence (KLF2, ID1, ID3, KANK3, RGCC)"
P[QK] = ((P[QUIESCENCE] - ref[QUIESCENCE].mean()) / ref[QUIESCENCE].std()).mean(1)
# clinical: Delorey days symptoms->death etc; CTA hours test->death
dm = pd.read_csv(f"{W}/data/delorey_supp/donor_metadata.csv").set_index("Donor")
num = lambda s: pd.to_numeric(s, errors="coerce")
P["days_ill"] = np.nan
P["pmi_h"] = np.nan
P["imv_days"] = np.nan
P["prior_heart_dz"] = np.nan
P["age"] = np.nan
dl = P.cohort.str.contains("Delorey")
P.loc[dl, "days_ill"] = num(P.index[dl].map(dm["Number of days: Symptoms to death"]))
P.loc[dl, "imv_days"] = num(P.index[dl].map(dm["IMV"]))
P.loc[dl, "prior_heart_dz"] = num(P.index[dl].map(dm["Pre-existing heart disease"]))


def pmi(s):
    s = str(s)
    h = float(s.split("h")[0]) if "h" in s else np.nan
    m = float(s.split("h")[1].split("min")[0]) if "min" in s else 0
    return h + m / 60


P.loc[dl, "pmi_h"] = (
    P.index[dl].map(dm[[c for c in dm.columns if c.startswith("Post-Mortem")][0]]).map(pmi)
)
ct = P.cohort.str.contains("CZ Biohub \\(eLife")
hrs = o.groupby("donorID", observed=True).test_positive_hrs_before_death.first()
ages = o.groupby("donorID", observed=True).age.first()
P.loc[ct, "days_ill"] = P.index[ct].map(hrs) / 24.0
P.loc[ct, "age"] = P.index[ct].map(ages)
vir = pd.read_csv(f"{W}/data/analysis/delorey_viral.csv", index_col=0)
P.loc[dl, "viral_per_million"] = P.index[dl].map(vir.viral_per_million)
P.to_csv(f"{W}/data/analysis/covid_heart_donors.csv")
print(P.groupby("cohort").agg(donors=("n_ec", "size"), ec=("n_ec", "sum")))
print()
progs = list(SETS) + [QK]
key = ["KLF2", "KLF4", "NOS3", "THBD", "ID1", "ID3", "KANK3", "RGCC"]


def bh(p):
    p = np.asarray(p, float)
    o_ = np.argsort(p)
    r = np.empty_like(p)
    m = len(p)
    q = p[o_] * m / np.arange(1, m + 1)
    q = np.minimum.accumulate(q[::-1])[::-1]
    r[o_] = np.minimum(q, 1)
    return r


tests = []
COV = ["COVID autopsy · Broad (Delorey 2021)", "COVID autopsy · CZ Biohub (eLife 2023)"]
CMP = [
    "Healthy · Reichart 2022",
    "Healthy · Heart Cell Atlas 2020",
    "DCM · Reichart 2022",
    "Postmortem · GTEx postmortem (Eraslan 2022)",
]
for c in COV:
    for r in CMP:
        a = P[P.cohort == c]
        b = P[P.cohort == r]
        for v in progs + key:
            if len(b) < 3:
                p = np.nan
            else:
                p = stats.mannwhitneyu(a[v], b[v]).pvalue
            tests.append(
                dict(
                    covid=c,
                    comparator=r,
                    var=v,
                    n_covid=len(a),
                    n_cmp=len(b),
                    covid_mean=a[v].mean(),
                    cmp_mean=b[v].mean(),
                    diff=a[v].mean() - b[v].mean(),
                    p=p,
                )
            )
T = pd.DataFrame(tests)
T["p_bh"] = np.nan
for (c, r), idx in T[T["var"].isin(progs)].groupby(["covid", "comparator"]).groups.items():
    T.loc[idx, "p_bh"] = bh(T.loc[idx, "p"])
T.to_csv(f"{W}/data/analysis/covid_heart_tests.csv", index=False)
pd.set_option("display.width", 220)
print(
    T[T["var"].isin([QK, "KLF2", "ID1", "ID3", "KANK3", "RGCC", "KLF2/4 protective program"])]
    .round(4)
    .to_string(index=False)
)
print(P.groupby("cohort")[key + [QK]].mean().round(2).T.to_string())
# within-COVID duration gradient (batch-free within cohort)
D = []
for c in COV:
    s = P[(P.cohort == c) & P.days_ill.notna()]
    for v in progs + key:
        r, p = stats.spearmanr(s.days_ill, s[v])
        D.append(dict(cohort=c, var=v, n=len(s), rho=r, p=p))
# pooled: rank within cohort
s = P[P.cohort.isin(COV) & P.days_ill.notna()].copy()
for v in progs + key + ["days_ill"]:
    s[v + "_r"] = s.groupby("cohort")[v].rank(pct=True)
for v in progs + key:
    r, p = stats.spearmanr(s["days_ill_r"], s[v + "_r"])
    D.append(dict(cohort="Both (ranked within cohort)", var=v, n=len(s), rho=r, p=p))
D = pd.DataFrame(D)
print()
print(D.round(4).to_string(index=False))
D.to_csv(f"{W}/data/analysis/covid_heart_duration.csv", index=False)
# confounders in Delorey
s = P[dl]
print("\nDelorey confounders (Spearman with KLF2/4 program):")
for v in ["pmi_h", "imv_days", "viral_per_million", "n_ec", "days_ill"]:
    for y in ["KLF2", QK]:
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
