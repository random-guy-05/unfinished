"""Atrial replication data from CZ CELLxGENE Census: Hulsmans 2023 (AF vs control left atrium) and large atrial atlases for localization."""

from pathlib import Path

import cellxgene_census as cc
from af_genes import GENES

OUTPUT = Path(__file__).resolve().parents[1] / "data/census"
DATASETS = {
    "hulsmans": "87a06a2a-16c6-42f7-af1b-529fad431051",
    "carebank": "8f4f8502-9170-4ac2-9707-3b6985ebfe5f",
    "periheart": "f1606894-59df-4794-a37f-baa7c6fb6de1",
    "hca": "d4e69e01-3ba2-4d6b-a15d-e7048f78f22e",
}


def download(census, name, dataset_id):
    cell_filter = f"dataset_id == '{dataset_id}' and tissue in ['left atrium auricular region','right atrium auricular region','left cardiac atrium','right cardiac atrium']"
    study = cc.get_anndata(
        census,
        "Homo sapiens",
        obs_value_filter=cell_filter,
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
    study.var.index = study.var.feature_name.astype(str)
    study.var.index.name = None
    study.var_names_make_unique()
    study.write_h5ad(OUTPUT / f"af_{name}.h5ad")
    print(
        name,
        study.shape,
        study.obs.disease.value_counts().to_dict(),
        study.obs.suspension_type.value_counts().to_dict(),
        flush=True,
    )


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with cc.open_soma(census_version="2025-11-08") as census:
        for name, dataset_id in DATASETS.items():
            download(census, name, dataset_id)
