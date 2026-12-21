"""Continue U01CA260513 Aim 3 (Zidar, Case Western; terminated 2025-03-24) with public data.
Aim 3: characterize immune cells, endothelial cells and cardiomyocytes in hearts with COVID-19-induced LV dysfunction vs controls.
Conceptual model tested: pre-existing immune dysfunction + CV risk -> endothelial loss of protective 'nodal regulators' (read here as
KLF2/KLF4 and their targets NOS3/THBD) -> endothelium cannot withstand COVID-specific inflammatory stimuli.
Data: Maatz et al. 2025 Nat Cardiovasc Res, LV snRNA-seq via CZ CELLxGENE Census (dataset fe7aae33...).
Unit = donor (pseudobulk); groups: healthy, post-COVID myocarditis, non-COVID myocarditis, post-vaccination, MIS-C.
"""

import scanpy as sc, pandas as pd, numpy as np, json, os, warnings
from scipy import stats

warnings.filterwarnings("ignore")
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
obs = pd.read_parquet(f"{W}/data/census/maatz_obs.parquet")
E = sc.read_h5ad(f"{W}/data/census/maatz_endothelial.h5ad")


def grp(d):
    d = str(d)
    return (
        "Post-COVID myocarditis"
        if d.startswith("post-COVID")
        else "Non-COVID myocarditis"
        if d.startswith("Non-COVID")
        else "Post-vaccination myocarditis"
        if d.startswith("Post-Vacc")
        else "MIS-C"
        if d.startswith("MIS-C")
        else "Healthy"
    )


for df in (obs, E.obs):
    df["group"] = df.donor_id.astype(str).map(grp)
order = [
    "Healthy",
    "Non-COVID myocarditis",
    "Post-COVID myocarditis",
    "Post-vaccination myocarditis",
    "MIS-C",
]

donors = obs.groupby("donor_id", observed=True).agg(
    group=("group", "first"),
    sex=("sex", "first"),
    age=("development_stage", "first"),
    assay=("assay", lambda x: x.astype(str).mode()[0]),
    tissue=("tissue", lambda x: x.astype(str).mode()[0]),
    nuclei=("cell_type", "size"),
)
comp = pd.crosstab(obs.donor_id.astype(str), obs.cell_type.astype(str), normalize="index") * 100
donors = donors.join(comp.add_prefix("pct_"))

# endothelial pseudobulk per donor
X = E.X.tocsr() if hasattr(E.X, "tocsr") else E.X
pb = pd.DataFrame(
    {
        d: np.asarray(X[np.where(E.obs.donor_id.astype(str) == d)[0]].sum(0)).ravel()
        for d in E.obs.donor_id.astype(str).unique()
    },
    index=E.var_names,
).T
ec_n = E.obs.donor_id.astype(str).value_counts()
cpm = pb.div(pb.sum(1), axis=0) * 1e6
lg = np.log2(cpm + 1)
sets = {
    "KLF2/4 protective program": ["KLF2", "KLF4", "NOS3", "THBD", "ASS1", "PI16", "TEK"],
    "Inflammatory activation": ["ICAM1", "VCAM1", "SELE", "SELP", "CCL2", "CXCL2", "IL6", "NFKBIA"],
    "Interferon response": [
        "ISG15",
        "IFI6",
        "IFIT1",
        "IFIT3",
        "MX1",
        "IFI44L",
        "STAT1",
        "CXCL10",
        "IFITM3",
    ],
    "Antigen presentation (MHC II)": ["HLA-DRA", "HLA-DRB1", "HLA-DPA1", "HLA-DPB1", "CD74", "CIITA"],
    "Pro-thrombotic": ["VWF", "F3", "SERPINE1", "PLAT", "F8"],
}
genes = [
    "KLF2",
    "KLF4",
    "NOS3",
    "THBD",
    "ICAM1",
    "VCAM1",
    "SELE",
    "CCL2",
    "CXCL10",
    "ISG15",
    "HLA-DRA",
    "SERPINE1",
    "VWF",
    "ACE2",
]
D = pd.DataFrame(index=lg.index)
D["group"] = D.index.map(donors.group)
D["assay"] = D.index.map(donors.assay)
D["ec_nuclei"] = D.index.map(ec_n)
for k, g in sets.items():
    g = [x for x in g if x in lg.columns]
    z = (lg[g] - lg.loc[D.group == "Healthy", g].mean()) / lg[g].std().replace(
        0, 1
    )  # z vs healthy, then mean
    D[k] = z.mean(1)
for g in genes:
    if g in lg.columns:
        D[g] = lg[g]
D = D[D.ec_nuclei >= 50]  # need enough endothelial nuclei for a stable pseudobulk


def compare(a, b, cols, sub=None):
    out = []
    S = D if sub is None else D[sub]
    for c in cols:
        x, y = S.loc[S.group == a, c].dropna(), S.loc[S.group == b, c].dropna()
        if len(x) < 3 or len(y) < 3:
            continue
        u, p = stats.mannwhitneyu(x, y)
        out.append(
            {
                "feature": c,
                "a": a,
                "b": b,
                "n_a": len(x),
                "n_b": len(y),
                "mean_a": round(float(x.mean()), 3),
                "mean_b": round(float(y.mean()), 3),
                "diff": round(float(x.mean() - y.mean()), 3),
                "p": float(f"{p:.2g}"),
            }
        )
    return out


feat = list(sets) + [g for g in genes if g in D.columns]
tests = (
    compare("Post-COVID myocarditis", "Healthy", feat)
    + compare("Post-COVID myocarditis", "Non-COVID myocarditis", feat)
    + compare("Non-COVID myocarditis", "Healthy", feat)
)
# sensitivity: same chemistry only (10x 3' v3) to rule out an assay artefact
v3 = D.assay == "10x 3' v3"
tests_v3 = compare("Post-COVID myocarditis", "Healthy", feat, v3)
# composition (all nuclei) by group
cc = [
    "pct_cardiac endothelial cell",
    "pct_myeloid cell",
    "pct_lymphocyte",
    "pct_cardiac muscle cell",
    "pct_fibroblast of cardiac tissue",
    "pct_mural cell",
]
comp_tests = []
for c in cc:
    for b in ["Healthy", "Non-COVID myocarditis"]:
        x, y = donors.loc[donors.group == "Post-COVID myocarditis", c], donors.loc[donors.group == b, c]
        u, p = stats.mannwhitneyu(x, y)
        comp_tests.append(
            {
                "feature": c.replace("pct_", ""),
                "a": "Post-COVID myocarditis",
                "b": b,
                "mean_a": round(float(x.mean()), 2),
                "mean_b": round(float(y.mean()), 2),
                "p": float(f"{p:.2g}"),
            }
        )

res = {
    "dataset": "Maatz et al. 2025, Nat Cardiovasc Res (doi 10.1038/s44161-025-00612-6)",
    "census": "2025-11-08",
    "order": order,
    "nuclei_total": int(len(obs)),
    "ec_nuclei": int(E.n_obs),
    "donors": donors.reset_index().assign(group=lambda x: x.group).round(2).to_dict("records"),
    "donor_counts": donors.group.value_counts().reindex(order).to_dict(),
    "assay_by_group": pd.crosstab(donors.group, donors.assay).to_dict("index"),
    "ec_donor_table": D.reset_index().rename(columns={"index": "donor_id"}).round(3).to_dict("records"),
    "group_means": D.groupby("group")[feat].mean().reindex(order).round(3).to_dict("index"),
    "tests": tests,
    "tests_v3_only": tests_v3,
    "composition_tests": comp_tests,
    "composition_means": donors.groupby("group")[cc]
    .mean()
    .reindex(order)
    .round(2)
    .rename(columns=lambda c: c.replace("pct_", ""))
    .to_dict("index"),
    "sets": sets,
}
json.dump(res, open(f"{W}/data/analysis/maatz_results.json", "w"), indent=1, default=str)
pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 100)
print(pd.crosstab(donors.group, donors.assay))
print(D.groupby("group")[["ec_nuclei"] + feat].mean().reindex(order).round(2).T)
print(pd.DataFrame(tests).to_string(index=False))
print("--- v3 only")
print(pd.DataFrame(tests_v3).to_string(index=False))
print(pd.DataFrame(comp_tests).to_string(index=False))
