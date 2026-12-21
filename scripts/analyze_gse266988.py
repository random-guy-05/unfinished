"""Continue NIH R00HL155845 (PI: L. Vila Ellis, terminated 2025-04-08).
Aim (from abstract): how lung capillary endothelial heterogeneity (Car4/Cap2 vs Cap1) arises and what role it plays in disease (BPD).
Data: GSE266988 (JCI Insight 2025, PMID 40763040) - whole-lung 10x scRNA-seq, room air (RA) vs neonatal hyperoxia (HOX);
      WT, global p53 null, Tek-Cre p53 endothelial mutant (2 replicates).
Steps: QC -> whole-lung clustering -> endothelial subset -> subtype annotation -> (1) replication checks, (2) new question:
       is the hyperoxic capillary injury sex-dependent? (within-sample female vs male cells, sex called from Xist / chrY genes).
Outputs: data/analysis/gse266988_results.json, site/fig_*.png
"""

import scanpy as sc, anndata as ad, pandas as pd, numpy as np, json, os, glob, warnings
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

warnings.filterwarnings("ignore")
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = f"{W}/data/geo/GSE266988"
OUT = f"{W}/data/analysis"
os.makedirs(OUT, exist_ok=True)
os.makedirs(f"{W}/site", exist_ok=True)
np.random.seed(0)

order = ["RA_wildtype", "HOX_wildtype", "RA_null", "HOX_null", "HOX_Tekmut1", "HOX_Tekmut2"]
nice = {
    "RA_wildtype": "Room air, WT",
    "HOX_wildtype": "Hyperoxia, WT",
    "RA_null": "Room air, p53 null",
    "HOX_null": "Hyperoxia, p53 null",
    "HOX_Tekmut1": "Hyperoxia, EC p53 KO #1",
    "HOX_Tekmut2": "Hyperoxia, EC p53 KO #2",
}
ads = []
for m in sorted(glob.glob(f"{G}/*_matrix.mtx.gz")):
    pre = m.replace("matrix.mtx.gz", "")
    a = sc.read_mtx(m).T
    f = pd.read_csv(pre + "features.tsv.gz", sep="\t", header=None)
    b = pd.read_csv(pre + "barcodes.tsv.gz", sep="\t", header=None)
    a.var_names = f[1].values
    a.var_names_make_unique()
    lab = os.path.basename(pre).split("_", 1)[1].rstrip("_")
    a.obs_names = [lab + "_" + x for x in b[0]]
    a.obs["label"] = lab
    ads.append(a)
A = ad.concat(ads, join="inner")
A.var["mt"] = A.var_names.str.startswith("mt-")
sc.pp.calculate_qc_metrics(A, qc_vars=["mt"], inplace=True, percent_top=None, log1p=False)
n_raw = A.obs.label.value_counts().reindex(order).to_dict()
A = A[(A.obs.n_genes_by_counts >= 300) & (A.obs.pct_counts_mt < 20)].copy()
n_qc = A.obs.label.value_counts().reindex(order).to_dict()
sc.pp.normalize_total(A, target_sum=1e4)
sc.pp.log1p(A)


def gm(X, g):
    return (
        np.asarray(X[:, g].X.mean(1)).ravel() if len(g) > 1 else np.asarray(X[:, g].X.todense()).ravel()
    )


# sex per cell (pups are pooled within samples)
fem = gm(A, ["Xist", "Tsix"])
male = gm(A, ["Ddx3y", "Eif2s3y", "Kdm5d", "Uty"])
A.obs["sex"] = np.where(
    (fem > 0.25) & (male == 0), "F", np.where((male > 0) & (fem == 0), "M", "unassigned")
)

# whole-lung clustering -> lineage per cluster
sc.pp.highly_variable_genes(A, n_top_genes=2000, batch_key="label")
sc.pp.pca(A, n_comps=30)
sc.pp.neighbors(A, n_neighbors=20)
sc.tl.leiden(A, resolution=0.8, flavor="igraph", n_iterations=2, key_added="cl")
lin_genes = {
    "Endothelial": ["Cdh5", "Pecam1", "Cldn5"],
    "Epithelial": ["Epcam", "Sftpc", "Ager"],
    "Mesenchymal": ["Col1a1", "Col3a1", "Pdgfra"],
    "Immune": ["Ptprc", "Cd74", "Lyz2"],
}
cm = pd.DataFrame(
    {
        k: A.obs.groupby("cl").apply(lambda s: float(gm(A[s.index], v).mean()))
        for k, v in lin_genes.items()
    }
)
lin = cm.idxmax(1)
second = cm.apply(lambda r: r.sort_values().iloc[-2], axis=1)
lin[(cm.max(1) - second) < 0.6] = "Doublet/ambiguous"
A.obs["lineage"] = A.obs.cl.map(lin)
lineage_counts = pd.crosstab(A.obs.label, A.obs.lineage).reindex(order).fillna(0).astype(int)

# --- p53 sanity check on Cdkn1a (p21), the canonical p53 target, by lineage and genotype
A.obs["Cdkn1a"] = gm(A, ["Cdkn1a"])
p21 = (
    A.obs[A.obs.lineage.isin(["Endothelial", "Mesenchymal", "Epithelial"])]
    .groupby(["label", "lineage"])
    .Cdkn1a.apply(lambda x: (x > 0).mean() * 100)
    .unstack()
    .reindex(order)
    .round(1)
)

# --- endothelial subset
E = A[A.obs.lineage == "Endothelial"].copy()
E = E[(gm(E, ["Cdh5"]) > 0) & (gm(E, ["Ptprc"]) == 0) & (gm(E, ["Epcam"]) == 0)].copy()
sc.pp.highly_variable_genes(E, n_top_genes=2000, batch_key="label")
sc.pp.pca(E, n_comps=25)
sc.pp.neighbors(E, n_neighbors=20)
sc.tl.umap(E, random_state=0)
sc.tl.leiden(E, resolution=0.6, flavor="igraph", n_iterations=2, key_added="ecl", random_state=0)
sets = {
    "Cap2 (aCap, Car4+)": ["Car4", "Apln", "Ednrb", "Tbx2", "Sirpa", "Fibin", "Chst1"],
    "Cap1 (gCap)": ["Gpihbp1", "Aplnr", "Plvap", "Kit", "Il7r", "Hpgd", "Sema3c"],
    "Artery": ["Gja5", "Bmx", "Efnb2", "Dkk2"],
    "Vein": ["Slc6a2", "Vwf", "Nr2f2", "Prss23"],
    "Lymphatic": ["Prox1", "Ccl21a", "Mmrn1", "Reln"],
    "Proliferating": ["Mki67", "Top2a", "Cenpf", "Birc5"],
}
prog = {
    "p53 targets": [
        "Cdkn1a",
        "Mdm2",
        "Bax",
        "Eda2r",
        "Phlda3",
        "Ccng1",
        "Zmat3",
        "Trp53inp1",
        "Aen",
        "Sesn2",
        "Bbc3",
        "Gtse1",
        "Ei24",
    ],
    "Oxidative stress": ["Hmox1", "Nqo1", "Srxn1", "Txnrd1", "Gclm", "Gsta3", "Slc7a11"],
    "Growth factors": ["Vegfa", "Pdgfb", "Hbegf", "Angpt2", "Edn1", "Kitl"],
}
for k, g in {**sets, **prog}.items():
    sc.tl.score_genes(E, [x for x in g if x in E.var_names], score_name=k, random_state=0)
S = E.obs.groupby("ecl")[list(sets)].mean()
Z = (S - S.mean()) / S.std()
E.obs["subtype"] = E.obs.ecl.map(Z.idxmax(1)).astype(str)
# guard: a 'Lymphatic' call needs Prox1; Prox1-negative Slc6a2/Vwf clusters are vein
prox = E.obs.groupby("ecl").apply(lambda s: float(gm(E[s.index], ["Prox1"]).mean()))
lab = Z.idxmax(1).copy()
lab[(lab == "Lymphatic") & (prox < 0.5)] = "Vein"
E.obs["subtype"] = E.obs.ecl.map(lab).astype(str)
marker_table = E.obs.groupby("ecl").apply(
    lambda s: pd.Series(
        {
            g: round(float(gm(E[s.index], [g]).mean()), 2)
            for g in [
                "Car4",
                "Apln",
                "Tbx2",
                "Gpihbp1",
                "Kit",
                "Hpgd",
                "Gja5",
                "Slc6a2",
                "Vwf",
                "Prox1",
                "Mki67",
                "Cdkn1a",
                "Hmox1",
            ]
        }
    )
)
marker_table["n"] = E.obs.ecl.value_counts()
marker_table["subtype"] = E.obs.groupby("ecl").subtype.first()

# a transitional capillary state emerging with EC p53 loss: capillary cluster most enriched in EC-KO vs WT hyperoxia
caps = ["Cap1 (gCap)", "Cap2 (aCap, Car4+)"]
ct = pd.crosstab(E.obs.ecl, E.obs.label, normalize="columns")
E.obs["subtype_fine"] = E.obs.subtype
enrich = ((ct.get("HOX_Tekmut1", 0) + ct.get("HOX_Tekmut2", 0)) / 2 + 1e-4) / (
    ct.get("HOX_wildtype", 0) + 1e-4
)
capcl = [c for c in Z.index if Z.idxmax(1)[c] in caps]
trans_cl = enrich.loc[capcl].idxmax()
trans_fold = float(enrich.loc[trans_cl])
if trans_fold >= 2:
    E.obs.loc[E.obs.ecl == trans_cl, "subtype_fine"] = "Transitional capillary"
sc.tl.rank_genes_groups(E, "subtype_fine", method="wilcoxon", n_genes=15)
top = {
    g: [
        str(x)
        for x in E.uns["rank_genes_groups"]["names"][g]
        if not str(x).startswith(("Rp", "mt-", "Gm"))
    ][:12]
    for g in E.obs.subtype_fine.unique()
}
trans_vs_cap2 = []
if "Transitional capillary" in set(E.obs.subtype_fine):
    sub = E[E.obs.subtype_fine.isin(["Transitional capillary", caps[1]])].copy()
    sc.tl.rank_genes_groups(
        sub,
        "subtype_fine",
        groups=["Transitional capillary"],
        reference=caps[1],
        method="wilcoxon",
        n_genes=200,
    )
    rg = sc.get.rank_genes_groups_df(sub, "Transitional capillary")
    rg = rg[~rg.names.str.startswith(("Rp", "mt-", "Gm")) & (rg.pvals_adj < 1e-10)]
    trans_vs_cap2 = rg.head(20)[["names", "logfoldchanges"]].round(2).values.tolist()

comp = (pd.crosstab(E.obs.label, E.obs.subtype_fine, normalize="index") * 100).reindex(order).round(1)
cnt = pd.crosstab(E.obs.label, E.obs.subtype_fine).reindex(order).fillna(0)
cap1_share = (cnt["Cap1 (gCap)"] / cnt[caps].sum(1) * 100).round(1)
capE = E.obs[E.obs.subtype_fine.isin(caps + ["Transitional capillary"])]
progs = capE.groupby(["label", "subtype_fine"])[list(prog)].mean().round(3)
E.obs["Cdkn1a"] = gm(E, ["Cdkn1a"])
capE = E.obs[E.obs.subtype_fine.isin(caps + ["Transitional capillary"])]
p21_ec = (
    capE.groupby(["label", "subtype_fine"])
    .Cdkn1a.apply(lambda x: (x > 0).mean() * 100)
    .unstack()
    .reindex(order)
    .round(1)
)

# --- NEW QUESTION: sex dependence, within the same sample (same litter pool, same chamber, same library)
sexrows = []
for lab in order:
    o = E.obs[(E.obs.label == lab)]
    for s in ["F", "M"]:
        q = o[o.sex == s]
        qc = q[q.subtype_fine.isin(caps)]
        if len(qc) < 80:
            continue
        sexrows.append(
            {
                "sample": lab,
                "sex": s,
                "ec_cells": int(len(q)),
                "cap_cells": int(len(qc)),
                "cap1_share": round(100 * (qc.subtype_fine == "Cap1 (gCap)").mean(), 1),
                "transitional_pct": round(
                    100 * float((q.subtype_fine == "Transitional capillary").mean()), 1
                ),
                "p53_cap2": round(float(qc[qc.subtype_fine == caps[1]]["p53 targets"].mean()), 3),
                "p53_cap1": round(float(qc[qc.subtype_fine == caps[0]]["p53 targets"].mean()), 3),
                "p21_pos_caps": round(100 * float((qc.Cdkn1a > 0).mean()), 1),
                "stress_caps": round(float(qc["Oxidative stress"].mean()), 3),
            }
        )
# statistics within samples that have both sexes: Fisher test on Cap1 share, Mann-Whitney on p53 score in caps
sextests = []
for lab in order:
    o = E.obs[(E.obs.label == lab) & E.obs.subtype_fine.isin(caps)]
    f, m = o[o.sex == "F"], o[o.sex == "M"]
    if len(f) < 80 or len(m) < 80:
        continue
    tab = [
        [(f.subtype_fine == caps[0]).sum(), (f.subtype_fine == caps[1]).sum()],
        [(m.subtype_fine == caps[0]).sum(), (m.subtype_fine == caps[1]).sum()],
    ]
    orr, pf = stats.fisher_exact(tab)
    u, pm = stats.mannwhitneyu(m["p53 targets"], f["p53 targets"])
    sextests.append(
        {
            "sample": lab,
            "F_caps": int(len(f)),
            "M_caps": int(len(m)),
            "cap1_odds_ratio_F_vs_M": round(float(orr), 2),
            "p_cap1": float(f"{pf:.2e}"),
            "p53_M_minus_F": round(float(m["p53 targets"].mean() - f["p53 targets"].mean()), 3),
            "p_p53": float(f"{pm:.2e}"),
        }
    )

res = {
    "grant": "R00HL155845",
    "dataset": "GSE266988",
    "pmid": "40763040",
    "order": order,
    "nice": nice,
    "cells_raw": n_raw,
    "cells_qc": n_qc,
    "lineage_counts": lineage_counts.to_dict("index"),
    "p21_pos_pct_by_lineage": p21.to_dict("index"),
    "ec_cells": E.obs.label.value_counts().reindex(order).to_dict(),
    "ec_marker_table": marker_table.reset_index().to_dict("records"),
    "transitional_cluster": {"cluster": str(trans_cl), "fold_ECKO_vs_WT_HOX": round(trans_fold, 2)},
    "ec_composition_pct": comp.fillna(0).to_dict("index"),
    "cap1_share_of_capillaries": cap1_share.to_dict(),
    "programs_caps": {f"{a}|{b}": v for (a, b), v in progs.to_dict("index").items()},
    "p21_pos_caps": p21_ec.to_dict("index"),
    "sex_counts_ec": pd.crosstab(E.obs.label, E.obs.sex)
    .reindex(order)
    .fillna(0)
    .astype(int)
    .to_dict("index"),
    "sex_rows": sexrows,
    "sex_tests": sextests,
    "top_markers": top,
    "transitional_vs_cap2": trans_vs_cap2,
}
json.dump(res, open(f"{OUT}/gse266988_results.json", "w"), indent=1, default=str)

pal = {
    "Cap1 (gCap)": "#1f6fb2",
    "Cap2 (aCap, Car4+)": "#e4572e",
    "Transitional capillary": "#f2a900",
    "Artery": "#6a3d9a",
    "Vein": "#4d8b55",
    "Lymphatic": "#8d99ae",
    "Proliferating": "#2b2b2b",
}
E.obs["subtype_fine"] = pd.Categorical(
    E.obs.subtype_fine, [k for k in pal if k in set(E.obs.subtype_fine)]
)
E.uns["subtype_fine_colors"] = [pal[k] for k in E.obs.subtype_fine.cat.categories]
fig, ax = plt.subplots(1, 3, figsize=(16, 5))
sc.pl.umap(
    E,
    color="subtype_fine",
    ax=ax[0],
    show=False,
    frameon=False,
    title="Endothelial subtypes",
    size=6,
    legend_loc="on data",
    legend_fontsize=8,
)
E.obs["cond"] = pd.Categorical(
    np.where(E.obs.label.str.startswith("RA"), "Room air", "Hyperoxia"), ["Room air", "Hyperoxia"]
)
E.uns["cond_colors"] = ["#9ab8d6", "#c0392b"]
sc.pl.umap(E, color="cond", ax=ax[1], show=False, frameon=False, title="Condition", size=6)
sc.pl.umap(
    E,
    color="p53 targets",
    ax=ax[2],
    show=False,
    frameon=False,
    title="p53 target program",
    cmap="magma",
    size=6,
    vmax="p99",
)
plt.tight_layout()
plt.savefig(f"{W}/site/fig_umap.png", dpi=120, transparent=True)
plt.close()
E.obs.columns = [c.replace("/", "-") for c in E.obs.columns]
E.write_h5ad(f"{OUT}/gse266988_endothelial.h5ad", compression="gzip")
pd.set_option("display.width", 250, "display.max_columns", 30)
print(lineage_counts)
print(p21)
print(marker_table)
print(comp)
print("Cap1 share", cap1_share.to_dict())
print(p21_ec)
print(progs)
print(pd.DataFrame(sexrows))
print(pd.DataFrame(sextests))
print("transitional", trans_cl, trans_fold, trans_vs_cap2)
for k, v in top.items():
    print(k, v)
