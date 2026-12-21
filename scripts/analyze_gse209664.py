"""Independent test of the sex question in GSE209664 (P14 whole lung, 3 female + 3 male mice per arm, room air vs hyperoxia).
Unit of analysis = mouse. Capillary identity from the authors' labels (CAR4+ = Cap2/aCap, PLVAP+ = Cap1/gCap) and, as a check,
from the same marker scores used for GSE266988.
"""

import scanpy as sc, anndata as ad, pandas as pd, numpy as np, scipy.io as sio, json, os, warnings
from scipy import stats

warnings.filterwarnings("ignore")
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = f"{W}/data/geo/GSE209664/ec"
X = sio.mmread(f"{D}/matrix.mtx").T.tocsr()
genes = pd.read_csv(f"{D}/genes.tsv", header=None)[0].values
meta = pd.read_csv(f"{D}/meta.csv", index_col=0)
A = ad.AnnData(X, obs=meta)
A.var_names = genes
A.var_names_make_unique()
A = A[A.obs.percent_mt < 25].copy()
sc.pp.normalize_total(A, target_sum=1e4)
sc.pp.log1p(A)
sets = {
    "Cap2": ["Car4", "Apln", "Ednrb", "Tbx2", "Sirpa", "Fibin", "Chst1"],
    "Cap1": ["Gpihbp1", "Aplnr", "Plvap", "Kit", "Il7r", "Hpgd", "Sema3c"],
    "p53": [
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
}
for k, g in sets.items():
    sc.tl.score_genes(A, [x for x in g if x in A.var_names], score_name=k, random_state=0)
cdk = A[:, "Cdkn1a"].X
A.obs["p21"] = np.asarray(cdk.todense()).ravel() > 0
auth = A.obs.CellType_finename.map(
    {"CAR4+ Endothelial Cells": "Cap2", "PLVAP+ Endothelial Cells": "Cap1"}
)
A.obs["cap_auth"] = auth
cap_cells = A.obs.CellType_finename.isin(["CAR4+ Endothelial Cells", "PLVAP+ Endothelial Cells"])
A.obs["cap_mark"] = np.where(cap_cells, np.where(A.obs.Cap2 > A.obs.Cap1, "Cap2", "Cap1"), None)
agree = float((A.obs.loc[cap_cells, "cap_mark"] == A.obs.loc[cap_cells, "cap_auth"]).mean())

rows = []
for ind, o in A.obs.groupby("individual"):
    c = o[o.cap_auth.notna()]
    rows.append(
        {
            "mouse": ind,
            "sex": o.sex.iloc[0],
            "condition": o.condition.iloc[0],
            "ec": int(len(o)),
            "caps": int(len(c)),
            "cap1_share": round(100 * float((c.cap_auth == "Cap1").mean()), 1),
            "cap1_share_markers": round(100 * float((c.cap_mark == "Cap1").mean()), 1),
            "p53_caps": round(float(c.p53.mean()), 3),
            "p53_cap2": round(float(c[c.cap_auth == "Cap2"].p53.mean()), 3),
            "p21_pos_caps": round(100 * float(c.p21.mean()), 1),
        }
    )
M = pd.DataFrame(rows).sort_values(["condition", "sex", "mouse"])


def tt(metric, cond):
    f = M[(M.condition == cond) & (M.sex == "female")][metric]
    m = M[(M.condition == cond) & (M.sex == "male")][metric]
    t, p = stats.ttest_ind(m, f, equal_var=False)
    return {
        "metric": metric,
        "condition": cond,
        "female_mean": round(float(f.mean()), 3),
        "male_mean": round(float(m.mean()), 3),
        "male_minus_female": round(float(m.mean() - f.mean()), 3),
        "p_welch": round(float(p), 3),
        "n": f"{len(f)} F / {len(m)} M",
    }


tests = [
    tt(k, c)
    for k in ["cap1_share", "cap1_share_markers", "p53_caps", "p21_pos_caps"]
    for c in ["room_air", "hyperoxia"]
]
# hyperoxia effect per sex (does each sex lose Cap1 share?)
eff = []
for s in ["female", "male"]:
    ra = M[(M.condition == "room_air") & (M.sex == s)]
    hx = M[(M.condition == "hyperoxia") & (M.sex == s)]
    t, p = stats.ttest_ind(hx.cap1_share, ra.cap1_share, equal_var=False)
    eff.append(
        {
            "sex": s,
            "ra_cap1": round(float(ra.cap1_share.mean()), 1),
            "hox_cap1": round(float(hx.cap1_share.mean()), 1),
            "change": round(float(hx.cap1_share.mean() - ra.cap1_share.mean()), 1),
            "p_welch": round(float(p), 3),
        }
    )
res = {
    "dataset": "GSE209664",
    "pmid": "36537711",
    "cells_ec": int(A.n_obs),
    "label_agreement": round(agree, 3),
    "mice": M.to_dict("records"),
    "tests": tests,
    "hyperoxia_effect_by_sex": eff,
}
json.dump(res, open(f"{W}/data/analysis/gse209664_results.json", "w"), indent=1)
pd.set_option("display.width", 220)
print("label agreement authors vs markers:", round(agree, 3))
print(M.to_string(index=False))
print(pd.DataFrame(tests).to_string(index=False))
print(pd.DataFrame(eff))
