"""Continue F31HL168956 (UC Davis): which cells carry the NLRP3 inflammasome in human atria, and does it rise in atrial fibrillation?
Unit = donor. Expression = counts per 10k per nucleus, averaged per donor and cell type (>= MIN nuclei), log1p.
Ambient test: if cardiomyocyte NLRP3 were only contamination from immune cells, its cardiomyocyte/macrophage ratio would match
that of genes made only by immune cells (CD163, F13A1, MRC1, ...)."""

import os, sys, json, numpy as np, pandas as pd, anndata as ad, scipy.sparse as sp, warnings
from scipy import stats

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
from af_genes import INFLAM, CORE, AMBIENT_IMMUNE

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN = 20


def harmonize(ct):
    c = str(ct).lower()
    for k, v in [
        ("lymphatic", "Lymphatic EC"),
        ("endocard", "Endocardial"),
        ("endotheli", "Endothelial"),
        ("cardiac muscle", "Cardiomyocyte"),
        ("cardiomyocyte", "Cardiomyocyte"),
        ("muscle cell of", " Cardiomyocyte"),
        ("fibroblast", "Fibroblast"),
        ("macrophage", "Macrophage"),
        ("mononuclear phagocyte", "Macrophage"),
        ("monocyte", "Monocyte"),
        ("dendritic", "Dendritic"),
        ("mast", "Mast"),
        ("pericyte", "Pericyte"),
        ("mural", "Pericyte"),
        ("smooth muscle", "Smooth muscle"),
        ("t cell", "Lymphoid"),
        ("b cell", "Lymphoid"),
        ("natural killer", "Lymphoid"),
        ("lymphocyte", "Lymphoid"),
        ("nk ", "Lymphoid"),
        ("adipocyte", "Adipocyte"),
        ("neur", "Neural"),
        ("schwann", "Neural"),
        ("glia", "Neural"),
        ("mesothel", "Epicardial"),
        ("epicard", "Epicardial"),
    ]:
        if k in c:
            return v.strip()
    return "Other"


def load(name):
    if name == "ellinor":
        a = ad.read_h5ad(f"{W}/data/geo/gse255612_genes.h5ad")
        m = {
            "Cardiomyocytes": "Cardiomyocyte",
            "Fibroblasts": "Fibroblast",
            "Macrophages": "Macrophage",
            "Pericytes": "Pericyte",
            "Endothelial_1": "Endothelial",
            "Endothelial_2": "Endothelial",
            "Adipocytes": "Adipocyte",
            "Vascular_Smooth_Muscle": "Smooth muscle",
            "Lymphocytes": "Lymphoid",
            "B_Cells": "Lymphoid",
            "Lymphatic_Endothelial": "Lymphatic EC",
            "Neuronal": "Neural",
            "Epicardial_Cells": "Epicardial",
            "Mast_Cells": "Mast",
            "Megakaryocytes": "Other",
        }
        a.obs["ct"] = a.obs.cell_type.map(m).fillna("Other")
        a.obs["donor"] = a.obs.donor_id.astype(str)
        a.obs["grp"] = a.obs.af.map({"case": "AF", "control": "No AF"})
        a.obs["tot"] = a.obs.total_counts
    else:
        a = ad.read_h5ad(f"{W}/data/census/af_{name}.h5ad")
        a.obs["ct"] = a.obs.cell_type.map(harmonize)
        a.obs["donor"] = a.obs.donor_id.astype(str)
        a.obs["grp"] = a.obs.disease.astype(str).map(
            lambda d: "AF" if "atrial fibrillation" in d else "No AF" if d == "normal" else d
        )
        a.obs["tot"] = a.obs.raw_sum
    return a


def pseudobulk(a, genes):
    genes = [g for g in genes if g in a.var_names]
    X = a[:, genes].X
    X = X.toarray() if sp.issparse(X) else np.asarray(X)
    cp = X / np.asarray(a.obs.tot, float)[:, None] * 1e4
    det = (X > 0).astype(float)
    df = pd.DataFrame(cp, columns=genes)
    dd = pd.DataFrame(det, columns=genes)
    um = pd.DataFrame(X, columns=genes)
    for f in (df, dd, um):
        f["donor"] = a.obs.donor.values
        f["ct"] = a.obs.ct.values
    keys = ["donor", "ct"]
    n = df.groupby(keys).size().rename("n")
    return df.groupby(keys).mean(), dd.groupby(keys).mean(), um.groupby(keys).sum(), n


def run(name):
    a = load(name)
    grp = a.obs.groupby("donor").grp.first()
    mean, frac, umis, n = pseudobulk(a, INFLAM + AMBIENT_IMMUNE)
    ok = n >= MIN
    mean, frac = mean[ok], frac[ok]
    out = {
        "name": name,
        "nuclei": int(a.n_obs),
        "donors": int(a.obs.donor.nunique()),
        "groups": grp.value_counts().to_dict(),
        "suspension": a.obs.suspension_type.astype(str).value_counts().to_dict()
        if "suspension_type" in a.obs
        else {"nucleus": int(a.n_obs)},
    }
    cts = [
        c
        for c in [
            "Cardiomyocyte",
            "Fibroblast",
            "Macrophage",
            "Monocyte",
            "Endothelial",
            "Pericyte",
            "Smooth muscle",
            "Lymphoid",
            "Mast",
            "Adipocyte",
        ]
        if c in mean.index.get_level_values("ct")
    ]
    # 1) localization: median over donors of % nuclei expressing and log1p mean CP10k
    loc = {}
    for g in INFLAM:
        if g not in mean.columns:
            continue
        loc[g] = {
            c: {
                "pct": round(float(frac.xs(c, level="ct")[g].median() * 100), 2),
                "expr": round(float(np.log1p(mean.xs(c, level="ct")[g]).median()), 3),
                "donors": int(len(frac.xs(c, level="ct"))),
            }
            for c in cts
        }
    # share of each gene's tissue UMIs by cell type (pooled)
    share = umis.groupby("ct").sum()
    share = (share / share.sum() * 100).round(1)
    out["share"] = {g: share[g].to_dict() for g in INFLAM if g in share}
    out["cell_share"] = (a.obs.ct.value_counts(normalize=True) * 100).round(1).to_dict()
    out["loc"] = loc
    # 2) ambient test in cardiomyocytes, per donor
    amb = [g for g in AMBIENT_IMMUNE if g in mean.columns and g not in ("CD74",)]
    amb_by = {}
    R = pd.DataFrame()
    ref = pd.Series(dtype=float)
    mac = mean.xs("Macrophage", level="ct")
    for C in ["Cardiomyocyte", "Fibroblast", "Endothelial"]:
        if (mean.index.get_level_values("ct") == C).sum() < 5:
            continue
        cm = mean.xs(C, level="ct")
        dn = cm.index.intersection(mac.index)
        RR = pd.DataFrame(
            {
                g: (cm.loc[dn, g] + 1e-3) / (mac.loc[dn, g] + 1e-3)
                for g in amb + [x for x in INFLAM if x in mean.columns]
            }
        )
        rf = np.log10(RR[amb]).median(1)
        tt = {}
        for g in INFLAM:
            if g not in RR:
                continue
            excess = np.log10(RR[g]) - rf
            w = stats.wilcoxon(excess) if len(excess) > 5 and excess.abs().sum() > 0 else None
            tt[g] = {
                "median_log10_excess": round(float(excess.median()), 2),
                "fold_over_ambient": round(float(10 ** excess.median()), 1),
                "p": float(f"{w.pvalue:.2g}") if w else None,
                "n": int(len(excess)),
                "ct_over_mac": round(float(RR[g].median()), 4),
            }
        amb_by[C] = {"ref_ct_over_mac": round(float(10 ** rf.median()), 4), "tests": tt}
        if C == "Cardiomyocyte":
            R, ref = RR, rf
    has_cm = "Cardiomyocyte" in amb_by
    out["ambient_ref_cm_over_mac"] = amb_by["Cardiomyocyte"]["ref_ct_over_mac"] if has_cm else None
    out["ambient_genes"] = amb
    out["ambient"] = amb_by["Cardiomyocyte"]["tests"] if has_cm else {}
    out["ambient_by_ct"] = amb_by
    # 3) AF vs no AF per cell type
    tests = []
    for c in ["Cardiomyocyte", "Fibroblast", "Macrophage", "Endothelial"]:
        if c not in mean.index.get_level_values("ct"):
            continue
        m = np.log1p(mean.xs(c, level="ct"))
        m["grp"] = m.index.map(grp)
        for g in CORE + ["IL18", "TXNIP", "NEK7"]:
            if g not in m:
                continue
            x = m[m.grp == "AF"][g]
            y = m[m.grp == "No AF"][g]
            if len(x) < 3 or len(y) < 3:
                continue
            tests.append(
                {
                    "ct": c,
                    "gene": g,
                    "n_af": len(x),
                    "n_ctrl": len(y),
                    "af": round(float(x.mean()), 3),
                    "ctrl": round(float(y.mean()), 3),
                    "diff": round(float(x.mean() - y.mean()), 3),
                    "p": stats.mannwhitneyu(x, y).pvalue,
                }
            )
    T = pd.DataFrame(tests)
    if len(T):
        p = T.p.values
        o = np.argsort(p)
        q = p[o] * len(p) / np.arange(1, len(p) + 1)
        q = np.minimum.accumulate(q[::-1])[::-1]
        T.loc[T.index[o], "p_bh"] = np.minimum(q, 1)
        T["p"] = T.p.map(lambda v: float(f"{v:.2g}"))
        T["p_bh"] = T.p_bh.map(lambda v: float(f"{v:.2g}"))
    out["af_tests"] = T.to_dict("records")
    # macrophage share of nuclei, AF vs not
    comp = pd.crosstab(a.obs.donor, a.obs.ct, normalize="index") * 100
    comp["grp"] = comp.index.map(grp)
    ct_t = {}
    for c in ["Macrophage", "Cardiomyocyte", "Fibroblast", "Lymphoid"]:
        if c in comp:
            x = comp[comp.grp == "AF"][c]
            y = comp[comp.grp == "No AF"][c]
            if len(x) >= 3 and len(y) >= 3:
                ct_t[c] = {
                    "af": round(float(x.mean()), 1),
                    "ctrl": round(float(y.mean()), 1),
                    "p": float(f"{stats.mannwhitneyu(x, y).pvalue:.2g}"),
                }
    out["composition"] = ct_t
    # per-donor table for plots: NLRP3 in CM / Fib / Mac, and ambient excess
    pdn = []
    for d in mean.index.get_level_values("donor").unique():
        row = {"donor": d, "grp": grp[d]}
        for c in ["Cardiomyocyte", "Fibroblast", "Macrophage", "Endothelial"]:
            for g in ["NLRP3", "PYCARD", "CASP1", "IL1B"]:
                if (d, c) in mean.index and g in mean:
                    row[f"{g}|{c}"] = round(float(np.log1p(mean.loc[(d, c), g])), 4)
        if d in R.index:
            for g in ["NLRP3", "PYCARD", "CASP1", "IL1B", "GSDMD", "IL18"] + amb:
                if g in R:
                    row[f"xs|{g}"] = round(float(np.log10(R.loc[d, g]) - ref[d]), 3)
        pdn.append(row)
    out["donor_table"] = pdn
    json.dump(out, open(f"{W}/data/analysis/af_{name}.json", "w"), indent=1, default=float)
    return out


if __name__ == "__main__":
    for nm in sys.argv[1:]:
        o = run(nm)
        print("#####", nm, o["nuclei"], o["donors"], o["groups"], o["suspension"])
        print("cell share", o["cell_share"])
        print("NLRP3 loc", {c: (v["pct"], v["expr"]) for c, v in o["loc"].get("NLRP3", {}).items()})
        for g in CORE:
            print(" share", g, o["share"].get(g))
        for C, v in o["ambient_by_ct"].items():
            print(
                "  amb",
                C,
                v["ref_ct_over_mac"],
                {
                    g: (t["fold_over_ambient"], t["p"])
                    for g, t in v["tests"].items()
                    if g in ("NLRP3", "PYCARD", "CASP1", "IL1B", "GSDMD", "IL18")
                },
            )
        print(pd.DataFrame(o["af_tests"]).to_string(index=False) if o["af_tests"] else "no AF tests")
        print("comp", o["composition"])
