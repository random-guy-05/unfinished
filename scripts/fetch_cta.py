"""Fetch endothelial gene expression from the COVID Tissue Atlas heart dataset."""

from pathlib import Path

import pandas as pd

import cta_api
from endothelial_gene_sets import GENES

DATA = Path(__file__).resolve().parents[1] / "data" / "census"
BATCH_SIZE = 30


def main():
    observations = pd.read_parquet(DATA / "cta_heart_obs.parquet")
    names = list(cta_api.var("name_0"))
    available = set(names)
    selected = [gene for gene in GENES if gene in available]
    print("missing", set(GENES) - available)

    expression = {}
    for start in range(0, len(selected), BATCH_SIZE):
        columns, indices = cta_api.genes(selected[start : start + BATCH_SIZE])
        for index, column in zip(indices, columns, strict=True):
            expression[names[index]] = column

    frame = pd.DataFrame(expression)
    frame.index = observations.index
    frame.to_parquet(DATA / "cta_heart_genes_lognorm.parquet")
    print(frame.shape)


if __name__ == "__main__":
    main()
