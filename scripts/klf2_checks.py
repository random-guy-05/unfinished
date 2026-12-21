"""Robustness of the KLF2 drop: genome-wide null (where does KLF2 rank among all endothelial genes?), specificity panel, clinical links."""

import os, numpy as np, pandas as pd, scanpy as sc, scipy.sparse as sp, warnings

warnings.filterwarnings("ignore")
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pb_all(a, key):
    a = a.copy()
    a.var_names_make_unique()
    tot = np.asarray(a.X.sum(1)).ravel()
    X = sp.csr_matrix(a.X).multiply(1 / tot[:, None] * 1e4).tocsr()
    d = a.obs[key].astype(str).values
    out = {}
    n = {}
    for u in np.unique(d):
        m = d == u
        n[u] = m.sum()
        out[u] = np.asarray(X[m].mean(0)).ravel()
    return pd.DataFrame(out, index=a.var_names).T, pd.Series(n)


D = sc.read_h5ad(f"{W}/data/geo/delorey_heart_ec.h5ad")
dpb, dn = pb_all(D, "donor")
dpb = dpb[dn >= 50]
res = {}
for k in ["reichart", "hca"]:
    a = sc.read_h5ad(f"{W}/data/census/ctrl_{k}_ec.h5ad")
    a.var_names_make_unique()
    a = a[a.obs.suspension_type == "nucleus"].copy()
    for dis in ["normal", "dilated cardiomyopathy"]:
        s = a[a.obs.disease == dis]
        if s.n_obs == 0:
            continue
        cpb, cn = pb_all(s, "donor_id")
        cpb = cpb[cn >= 50]
        g = dpb.columns.intersection(cpb.columns)
        expr = (dpb[g].mean() > 1) & (cpb[g].mean() > 1)  # >= 1 CP10k on average in both
        g = g[expr.values]
        lfc = np.log2(dpb[g].mean() + 0.1) - np.log2(cpb[g].mean() + 0.1)
        pct = (lfc < lfc["KLF2"]).mean() * 100
        # donor-level MWU for every gene -> how extreme is KLF2's p among all genes
        res[f"{k}:{dis}"] = dict(
            n_genes=len(g),
            klf2_lfc=float(lfc["KLF2"]),
            klf2_percentile=float(pct),
            median_lfc=float(lfc.median()),
            klf4_lfc=float(lfc.get("KLF4", np.nan)),
            klf4_percentile=float((lfc < lfc.get("KLF4", 0)).mean() * 100),
            panel={
                x: round(float(lfc[x]), 2)
                for x in [
                    "KLF2",
                    "KLF4",
                    "NOS3",
                    "THBD",
                    "PECAM1",
                    "CDH5",
                    "ERG",
                    "VWF",
                    "FOS",
                    "JUN",
                    "EGR1",
                    "ATF3",
                    "HSPA1A",
                    "CA4",
                    "ACKR1",
                    "GJA5",
                    "PLCG2",
                ]
                if x in lfc.index
            },
            most_down=lfc.sort_values().head(15).round(2).to_dict(),
        )
        print(k, dis, {kk: v for kk, v in res[f"{k}:{dis}"].items() if kk != "most_down"})
        print("  most down:", res[f"{k}:{dis}"]["most_down"])
pd.Series(res).to_json(f"{W}/data/analysis/klf2_genomewide.json")
