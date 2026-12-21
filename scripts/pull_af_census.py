"""Atrial replication data from CZ CELLxGENE Census: Hulsmans 2023 (AF vs control left atrium) and large atrial atlases for localization."""

import sys, os, cellxgene_census as cc

sys.path.insert(0, os.path.dirname(__file__))
from af_genes import GENES

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = cc.open_soma(census_version="2025-11-08")
DS = {
    "hulsmans": "87a06a2a-16c6-42f7-af1b-529fad431051",
    "carebank": "8f4f8502-9170-4ac2-9707-3b6985ebfe5f",
    "periheart": "f1606894-59df-4794-a37f-baa7c6fb6de1",
    "hca": "d4e69e01-3ba2-4d6b-a15d-e7048f78f22e",
}
for k, d in DS.items():
    vf = f"dataset_id == '{d}' and tissue in ['left atrium auricular region','right atrium auricular region','left cardiac atrium','right cardiac atrium']"
    a = cc.get_anndata(
        c,
        "Homo sapiens",
        obs_value_filter=vf,
        var_value_filter=f"feature_name in {GENES}",
        column_names={
            "obs": [
                "donor_id",
                "disease",
                "tissue",
                "assay",
                "cell_type",
                "sex",
                "development_stage",
                "suspension_type",
                "raw_sum",
                "nnz",
            ]
        },
    )
    a.var.index = a.var.feature_name.astype(str)
    a.var.index.name = None
    a.var_names_make_unique()
    a.write_h5ad(f"{W}/data/census/af_{k}.h5ad")
    print(
        k,
        a.shape,
        a.obs.disease.value_counts().to_dict(),
        a.obs.suspension_type.value_counts().to_dict(),
        flush=True,
    )
