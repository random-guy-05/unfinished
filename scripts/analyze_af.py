"""Compare expression by donor and cell type across atrial datasets."""

import argparse
import json
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd
from af_genes import AMBIENT_IMMUNE, CORE, INFLAM
from scipy import sparse, stats

DATA = Path(__file__).resolve().parents[1] / "data"
MIN_NUCLEI = 20
CELL_TYPES = ("Cardiomyocyte", "Fibroblast", "Macrophage", "Endothelial")
ELLINOR_LABELS = {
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


def harmonize(label):
    label = str(label).lower()
    for marker, cell_type in [
        ("lymphatic", "Lymphatic EC"),
        ("endocard", "Endocardial"),
        ("endotheli", "Endothelial"),
        ("cardiac muscle", "Cardiomyocyte"),
        ("cardiomyocyte", "Cardiomyocyte"),
        ("muscle cell of", "Cardiomyocyte"),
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
        if marker in label:
            return cell_type
    return "Other"


def study_path(name):
    if name == "ellinor":
        return DATA / "geo/gse255612_genes.h5ad"
    return DATA / "census" / f"af_{name}.h5ad"


def load(name):
    study = ad.read_h5ad(study_path(name))
    obs = study.obs
    obs["donor"] = obs.donor_id.astype(str)
    if name == "ellinor":
        # Cast before mapping so a new label can fall back to Other.
        obs["ct"] = obs.cell_type.astype(object).map(ELLINOR_LABELS).fillna("Other")
        obs["grp"] = obs.af.map({"case": "AF", "control": "No AF"})
        obs["tot"] = obs.total_counts
    else:
        obs["ct"] = obs.cell_type.map(harmonize)
        disease = obs.disease.astype(str)
        obs["grp"] = disease.replace("normal", "No AF").mask(
            disease.str.contains("atrial fibrillation", regex=False), "AF"
        )
        obs["tot"] = obs.raw_sum
    return study


def pseudobulk(study, genes):
    """Average per-nucleus CP10K and detection, keeping raw sums for tissue shares."""
    genes = [gene for gene in genes if gene in study.var_names]
    counts = study[:, genes].X
    counts = counts.toarray() if sparse.issparse(counts) else np.asarray(counts)
    totals = study.obs.tot.to_numpy(dtype=float)
    if not np.isfinite(totals).all() or (totals <= 0).any():
        raise ValueError("Every nucleus needs a finite, positive library size")

    # The selected gene panel is only part of the full library.
    keys = pd.MultiIndex.from_frame(study.obs[["donor", "ct"]])
    raw = pd.DataFrame(counts, columns=genes, index=keys)
    normalized = raw.div(totals, axis="index") * 1e4
    levels = ["donor", "ct"]
    grouped = raw.groupby(level=levels, observed=True)
    return (
        normalized.groupby(level=levels, observed=True).mean(),
        raw.gt(0).groupby(level=levels, observed=True).mean(),
        grouped.sum(),
        grouped.size().rename("n"),
    )


def ambient_signal(mean):
    # Use the median log ratio of the six reference genes within each donor.
    markers = [gene for gene in AMBIENT_IMMUNE if gene in mean and gene != "CD74"]
    genes = [gene for gene in INFLAM if gene in mean]
    by_type = {}
    cardiac_excess = pd.DataFrame()
    macrophages = mean.xs("Macrophage", level="ct")
    for cell_type in ("Cardiomyocyte", "Fibroblast", "Endothelial"):
        if (mean.index.get_level_values("ct") == cell_type).sum() < 5:
            continue
        cells = mean.xs(cell_type, level="ct")
        donors = cells.index.intersection(macrophages.index)
        panel = markers + genes
        ratios = (cells.loc[donors, panel] + 1e-3) / (
            macrophages.loc[donors, panel] + 1e-3
        )
        log_ratios = np.log10(ratios)
        background = log_ratios[markers].median(axis=1)
        excess = log_ratios.sub(background, axis="index")
        tests = {}
        for gene in genes:
            values = excess[gene]
            median = values.median()
            p = None
            if len(values) > 5 and values.abs().sum() > 0:
                p = float(f"{stats.wilcoxon(values).pvalue:.2g}")
            tests[gene] = {
                "median_log10_excess": round(float(median), 2),
                "fold_over_ambient": round(float(10**median), 1),
                "p": p,
                "n": len(values),
                "ct_over_mac": round(float(ratios[gene].median()), 4),
            }
        by_type[cell_type] = {
            "ref_ct_over_mac": round(float(10 ** background.median()), 4),
            "tests": tests,
        }
        if cell_type == "Cardiomyocyte":
            cardiac_excess = excess
    return by_type, markers, cardiac_excess


def rank_test(cases, controls):
    # With a single pooled value, every permutation has the same rank sum.
    if cases.eq(cases.iloc[0]).all() and controls.eq(cases.iloc[0]).all():
        return 1.0
    return stats.mannwhitneyu(cases, controls, alternative="two-sided").pvalue


def compare_groups(mean, groups):
    tests = []
    for cell_type in CELL_TYPES:
        if cell_type not in mean.index.get_level_values("ct"):
            continue
        expression = np.log1p(mean.xs(cell_type, level="ct"))
        labels = groups.reindex(expression.index)
        cases = expression.loc[labels == "AF"]
        controls = expression.loc[labels == "No AF"]
        if min(len(cases), len(controls)) < 3:
            continue
        for gene in CORE + ["IL18", "TXNIP", "NEK7"]:
            if gene not in expression:
                continue
            af, control = cases[gene], controls[gene]
            tests.append(
                {
                    "ct": cell_type,
                    "gene": gene,
                    "n_af": len(af),
                    "n_ctrl": len(control),
                    "af": round(float(af.mean()), 3),
                    "ctrl": round(float(control.mean()), 3),
                    "diff": round(float(af.mean() - control.mean()), 3),
                    "p": rank_test(af, control),
                }
            )
    if tests:
        # Correct across all cell types and genes before rounding for the report.
        adjusted = stats.false_discovery_control(
            [test["p"] for test in tests], method="bh"
        )
        for test, q in zip(tests, adjusted):
            test["p"] = float(f"{test['p']:.2g}")
            test["p_bh"] = float(f"{q:.2g}")
    return tests


def localization(mean, detection):
    """Report the median donor, giving each donor equal weight."""
    types = [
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
    expression = np.log1p(mean).groupby(level="ct", observed=True).median()
    detected = detection.groupby(level="ct", observed=True)
    percentages = detected.median() * 100
    donors = detected.size()
    return {
        gene: {
            cell: {
                "pct": round(float(percentages.loc[cell, gene]), 2),
                "expr": round(float(expression.loc[cell, gene]), 3),
                "donors": int(donors[cell]),
            }
            for cell in types
            if cell in expression.index
        }
        for gene in INFLAM
        if gene in mean
    }


def composition(obs, groups):
    percentages = pd.crosstab(obs.donor, obs.ct, normalize="index") * 100
    labels = groups.reindex(percentages.index)
    result = {}
    for cell in ("Macrophage", "Cardiomyocyte", "Fibroblast", "Lymphoid"):
        if cell not in percentages:
            continue
        cases = percentages.loc[labels == "AF", cell]
        controls = percentages.loc[labels == "No AF", cell]
        if min(len(cases), len(controls)) >= 3:
            result[cell] = {
                "af": round(float(cases.mean()), 1),
                "ctrl": round(float(controls.mean()), 1),
                "p": float(f"{rank_test(cases, controls):.2g}"),
            }
    return result


def donor_table(mean, groups, excess, markers):
    rows = []
    for donor in mean.index.get_level_values("donor").unique():
        row = {"donor": donor, "grp": groups[donor]}
        for cell in CELL_TYPES:
            if (donor, cell) not in mean.index:
                continue
            for gene in ("NLRP3", "PYCARD", "CASP1", "IL1B"):
                if gene in mean:
                    value = mean.loc[(donor, cell), gene]
                    row[f"{gene}|{cell}"] = round(float(np.log1p(value)), 4)
        if donor in excess.index:
            for gene in CORE + ["IL18"] + markers:
                if gene in excess:
                    row[f"xs|{gene}"] = round(float(excess.loc[donor, gene]), 3)
        rows.append(row)
    return rows


def analyze(study, name):
    obs = study.obs
    groups = obs.groupby("donor").grp.first()
    mean, detection, counts, sizes = pseudobulk(study, INFLAM + AMBIENT_IMMUNE)

    # Pool every nucleus for tissue shares. Only donor-level statistics use the cutoff.
    pooled = counts.groupby("ct").sum()
    shares = (pooled / pooled.sum() * 100).round(1)
    eligible = sizes >= MIN_NUCLEI
    mean = mean[eligible]
    by_type, markers, excess = ambient_signal(mean)
    cardiac = by_type.get("Cardiomyocyte", {})
    return {
        "name": name,
        "nuclei": int(study.n_obs),
        "donors": int(obs.donor.nunique()),
        "groups": groups.value_counts().to_dict(),
        "suspension": obs.suspension_type.astype(str).value_counts().to_dict()
        if "suspension_type" in obs
        else {"nucleus": int(study.n_obs)},
        "share": {gene: shares[gene].to_dict() for gene in INFLAM if gene in shares},
        "cell_share": (obs.ct.value_counts(normalize=True) * 100).round(1).to_dict(),
        "loc": localization(mean, detection[eligible]),
        "ambient_ref_cm_over_mac": cardiac.get("ref_ct_over_mac"),
        "ambient_genes": markers,
        "ambient": cardiac.get("tests", {}),
        "ambient_by_ct": by_type,
        "af_tests": compare_groups(mean, groups),
        "composition": composition(obs, groups),
        "donor_table": donor_table(mean, groups, excess, markers),
    }


def run(name):
    out = analyze(load(name), name)
    output = DATA / "analysis" / f"af_{name}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(out, indent=1, default=float))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "studies",
        nargs="+",
        choices=["ellinor", "carebank", "hulsmans", "periheart", "hca"],
    )
    studies = parser.parse_args().studies
    missing = [
        str(study_path(name)) for name in studies if not study_path(name).is_file()
    ]
    if missing:
        parser.error("Missing study files: " + ", ".join(missing))
    for name in studies:
        result = run(name)
        print(
            f"{name}: {result['nuclei']} nuclei, {result['donors']} donors, {len(result['af_tests'])} AF tests"
        )


if __name__ == "__main__":
    main()
