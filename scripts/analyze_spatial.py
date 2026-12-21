"""Spatial check for F31HL168956: in human atrial tissue sections, does NLRP3 RNA sit with macrophages or with heart muscle,
and is it higher in fibro-fatty remodeled tissue beyond what macrophage content explains?
Healthy: Heart Cell Atlas Visium (Kanemaru 2023), 4 left + 4 right atrial sections, with cell2location abundances.
Remodeled: GSE331446 (2026), 6 right atrial appendage FFPE Visium sections with fibro-fatty remodeling (atrial cardiomyopathy).
Per section: Poisson GLM of NLRP3 UMIs with log(total UMIs) offset on z-scored macrophage, muscle, fibrosis and fat scores."""

import os, glob, json, warnings, numpy as np, pandas as pd, scanpy as sc, anndata as ad, scipy.sparse as sp
import statsmodels.api as smm

warnings.filterwarnings("ignore")
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = {
    "Macrophage": ["CD163", "F13A1", "MRC1", "LYVE1", "C1QA", "C1QB", "C1QC", "MS4A6A"],
    "Heart muscle": ["TTN", "MYH6", "MYL7", "NPPA", "MYL4", "RYR2"],
    "Fibrosis": ["COL1A1", "COL1A2", "COL3A1", "DCN", "LUM", "POSTN"],
    "Fat": ["ADIPOQ", "PLIN1", "PLIN4", "LEP"],
}
TEST = ["NLRP3", "IL1B", "PYCARD", "CASP1", "GSDMD", "IL18"]


def sections():
    out = []
    for f, reg in [
        ("adf0db98-05e8-4834-8ae5-a93e91f56fce", "Left atrium"),
        ("affa05cf-6f7a-4868-87d9-a33664680139", "Right atrium"),
    ]:
        a = ad.read_h5ad(f"{W}/data/spatial/{f}.h5ad")
        r = a.raw.to_adata()
        r.var_names = (
            a.raw.var["feature_name"].astype(str).values
            if "feature_name" in a.raw.var
            else a.var["feature_name"].astype(str).values
        )
        r.var_names_make_unique()
        r.obs = a.obs.copy()
        r.obsm["spatial"] = a.obsm["spatial"]
        for s in r.obs.sangerID.unique():
            x = r[r.obs.sangerID == s].copy()
            x.uns["name"] = f"{reg} · {s}"
            x.uns["set"] = "Healthy donor (Heart Cell Atlas)"
            out.append(x)
    for d in sorted(glob.glob(f"{W}/data/spatial/GSE331446/Sample_*")):
        h = f"{d}/filtered_feature_bc_matrix.h5"
        x = (
            sc.read_10x_h5(h)
            if os.path.exists(h)
            else sc.read_10x_mtx(f"{d}/filtered_feature_bc_matrix")
        )
        x.var_names_make_unique()
        x.uns["name"] = "Remodeled right atrium · " + os.path.basename(d).replace("Sample_", "")
        x.uns["set"] = "Fibro-fatty remodeled (GSE331446)"
        pos = f"{d}/spatial/tissue_positions.csv"
        if os.path.exists(pos):
            p = pd.read_csv(pos).set_index("barcode")
            x.obsm["spatial"] = p.loc[x.obs_names, ["pxl_col_in_fullres", "pxl_row_in_fullres"]].values
        out.append(x)
    return out


def score(x):
    X = x.X.tocsr() if sp.issparse(x.X) else sp.csr_matrix(x.X)
    tot = np.asarray(X.sum(1)).ravel()
    keep = tot >= 500
    x = x[keep].copy()
    X = X[keep]
    tot = tot[keep]
    names = list(x.var_names)
    idx = {g: names.index(g) for g in names if g in sum(S.values(), []) + TEST}
    lg = lambda g: np.log1p(np.asarray(X[:, idx[g]].todense()).ravel() / tot * 1e4)
    sc_ = {k: np.mean([lg(g) for g in v if g in idx], axis=0) for k, v in S.items()}
    cnt = {g: np.asarray(X[:, idx[g]].todense()).ravel() for g in TEST if g in idx}
    return x, tot, sc_, cnt


def glm(y, tot, Z):
    Xd = smm.add_constant(pd.DataFrame(Z))
    m = smm.GLM(y, Xd, family=smm.families.Poisson(), offset=np.log(tot)).fit(cov_type="HC0")
    return {
        k: {"rr": round(float(np.exp(m.params[k])), 2), "p": float(f"{m.pvalues[k]:.2g}")} for k in Z
    }


res = []
maps = {}
for x in sections():
    x, tot, s, c = score(x)
    Z = {k: (v - v.mean()) / (v.std() or 1) for k, v in s.items()}
    row = {
        "name": x.uns["name"],
        "set": x.uns["set"],
        "spots": int(x.n_obs),
        "umi_median": int(np.median(tot)),
    }
    for g, y in c.items():
        if y.sum() < 15:
            row[g] = None
            continue
        row[g] = glm(y, tot, Z)
        row[g]["umis"] = int(y.sum())
    # simple contrast: NLRP3 per 10k UMIs in top-decile macrophage spots vs muscle-rich, macrophage-poor spots
    y = c["NLRP3"]
    mac = s["Macrophage"]
    cm = s["Heart muscle"]
    top = mac >= np.quantile(mac, 0.9)
    musc = (mac <= np.median(mac)) & (cm >= np.median(cm))
    row["nlrp3_mac_rich"] = float(y[top].sum() / tot[top].sum() * 1e4)
    row["nlrp3_muscle_rich"] = float(y[musc].sum() / tot[musc].sum() * 1e4)
    if "aCM1" in x.obs:  # cell2location check (healthy only)
        macab = (
            x.obs[
                [
                    k
                    for k in [
                        "LYVE1+IGF1+MP",
                        "LYVE1+TIMD4+MP",
                        "LYVE1+MP_cycling",
                        "MoMP",
                        "CD14+Mo",
                        "CD16+Mo",
                    ]
                    if k in x.obs
                ]
            ]
            .sum(1)
            .values
        )
        cmab = x.obs[[k for k in x.obs.columns if k.startswith("aCM")]].sum(1).values
        fbab = x.obs[[k for k in x.obs.columns if k.startswith("FB")]].sum(1).values
        Zc = {
            "Macrophage": np.log1p(macab),
            "Heart muscle": np.log1p(cmab),
            "Fibroblast": np.log1p(fbab),
        }
        Zc = {k: (v - v.mean()) / (v.std() or 1) for k, v in Zc.items()}
        row["c2l"] = glm(y, tot, Zc) if y.sum() >= 15 else None
    res.append(row)
    if "spatial" in x.obsm and x.uns["name"] in (
        "Right atrium · HCAHeartST10238251",
        "Remodeled right atrium · 9A",
    ):
        xy = np.asarray(x.obsm["spatial"], float)
        maps[x.uns["name"]] = [
            [round(float(a), 1), round(float(b), 1), round(float(z), 2), int(n), round(float(f), 2)]
            for (a, b), z, n, f in zip(xy, Z["Macrophage"], y, Z["Fibrosis"])
        ]
R = pd.DataFrame(res)
print(
    R[["name", "spots", "umi_median", "nlrp3_mac_rich", "nlrp3_muscle_rich"]]
    .round(3)
    .to_string(index=False)
)
for _, r in R.iterrows():
    print(r["name"], "| NLRP3", r["NLRP3"], "| IL1B", r["IL1B"], "| c2l", r.get("c2l"))
json.dump(
    {"sections": res, "maps": maps}, open(f"{W}/data/analysis/spatial_nlrp3.json", "w"), default=float
)
