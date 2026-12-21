"""Delorey et al. 2021 (GSE171668) COVID-19 autopsy hearts: CellBender counts -> QC -> lineage clusters -> endothelial pseudobulk per donor."""

import glob
import os
import re
from pathlib import Path

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def heart_donors(metadata):
    donors = {}
    for record in metadata.split("^SAMPLE")[1:]:
        if "tissue: heart" not in record or "cellbender counts" not in record:
            continue
        sample = re.search(r"sampleID: (\S+)", record)
        donor = re.search(r"donor: (D\d+)", record)
        if not sample or not donor:
            raise ValueError("Missing sample ID or donor in a heart sample record")
        donors[sample.group(1)] = donor.group(1)
    return donors


def main():
    import anndata as ad
    import numpy as np
    import pandas as pd
    import scanpy as sc

    metadata = Path(W, "data/geo/GSE171668_samples.soft").read_text(encoding="utf-8")
    meta = heart_donors(metadata)
    samples = []
    for f in sorted(glob.glob(f"{W}/data/geo/GSE171668_heart/*.h5")):
        sid = re.search(r"GSM\d+_(.+?)_out", f).group(1)
        a = sc.read_10x_h5(f)
        a.var_names_make_unique()
        vir = a.var_names.str.startswith("SARSCoV2") | a.var_names.str.startswith(
            "GRCh38premrna_SARS"
        )
        a.obs["viral_umi"] = np.asarray(a[:, vir].X.sum(1)).ravel()
        a = a[:, ~vir].copy()
        a.var_names = [v.replace("GRCh38premrna_", "") for v in a.var_names]
        a.var_names_make_unique()
        a.obs["sample"] = sid
        a.obs["donor"] = meta[sid]
        a.obs_names = [f"{sid}_{b}" for b in a.obs_names]
        samples.append(a)
    heart = ad.concat(samples, join="inner")
    heart.var_names_make_unique()
    heart.var["mt"] = heart.var_names.str.startswith("MT-")
    sc.pp.calculate_qc_metrics(
        heart, qc_vars=["mt"], inplace=True, percent_top=None, log1p=False
    )
    print("raw", heart.shape)
    heart = heart[
        (heart.obs.n_genes_by_counts >= 300) & (heart.obs.pct_counts_mt < 5)
    ].copy()
    print("qc", heart.shape)
    heart.layers["counts"] = heart.X.copy()
    sc.pp.normalize_total(heart, target_sum=1e4)
    sc.pp.log1p(heart)
    sc.pp.highly_variable_genes(heart, n_top_genes=3000, batch_key="sample")
    sc.pp.pca(heart, n_comps=30, mask_var="highly_variable")
    sc.pp.neighbors(heart)
    sc.tl.leiden(heart, resolution=1.0, flavor="igraph", n_iterations=2)
    markers = {
        "Endothelial": ["PECAM1", "VWF", "CDH5", "EGFL7", "FLT1", "ERG"],
        "Cardiomyocyte": ["TTN", "MYH7", "RYR2", "TNNT2"],
        "Fibroblast": ["DCN", "LUM", "COL1A2", "ABCA8"],
        "Pericyte": ["RGS5", "PDGFRB", "KCNJ8", "ABCC9"],
        "Smooth muscle": ["MYH11", "ACTA2", "DES"],
        "Myeloid": ["CD163", "F13A1", "MRC1", "LYVE1"],
        "Lymphoid": ["PTPRC", "CD3E", "IL7R", "NKG7"],
        "Lymphatic": ["PROX1", "CCL21", "TFF3", "MMRN1"],
        "Adipocyte": ["ADIPOQ", "PLIN1"],
        "Neural": ["NRXN1", "PLP1"],
        "Endocardial": ["NPR3", "SMOC1", "PLVAP"],
    }
    for k, g in markers.items():
        sc.tl.score_genes(
            heart, [x for x in g if x in heart.var_names], score_name="s_" + k
        )
    scores = heart.obs.groupby("leiden")[
        [c for c in heart.obs if c.startswith("s_")]
    ].mean()
    lab = scores.idxmax(1).str[2:]
    # lymphatic guard: endothelial cluster with high lymphatic score -> lymphatic
    for cl in lab.index:
        if (
            lab[cl] == "Endothelial"
            and scores.loc[cl, "s_Lymphatic"] > 0.5 * scores.loc[cl, "s_Endothelial"]
        ):
            lab[cl] = "Lymphatic"
    heart.obs["lineage"] = heart.obs.leiden.map(lab).astype(str)
    print(pd.crosstab(heart.obs.leiden, heart.obs.lineage).idxmax(1).to_dict())
    print(heart.obs.lineage.value_counts().to_dict())
    comp = pd.crosstab(heart.obs.donor, heart.obs.lineage)
    comp.to_csv(f"{W}/data/analysis/delorey_composition.csv")
    vir = heart.obs.groupby("donor").agg(
        viral_umi=("viral_umi", "sum"),
        total=("total_counts", "sum"),
        nuclei=("viral_umi", "size"),
    )
    vir["viral_per_million"] = vir.viral_umi / vir.total * 1e6
    vir.to_csv(f"{W}/data/analysis/delorey_viral.csv")
    print(vir)
    endothelial = heart[heart.obs.lineage == "Endothelial"].copy()
    endothelial.X = endothelial.layers["counts"]
    del endothelial.layers["counts"]
    endothelial.write_h5ad(f"{W}/data/geo/delorey_heart_ec.h5ad")
    heart.obs[
        [
            "sample",
            "donor",
            "lineage",
            "leiden",
            "total_counts",
            "n_genes_by_counts",
            "viral_umi",
        ]
    ].to_csv(f"{W}/data/analysis/delorey_obs.csv.gz")
    print("EC per donor", endothelial.obs.donor.value_counts().to_dict())


if __name__ == "__main__":
    main()
