"""COVID Tissue Atlas heart (CZ Biohub; eLife 2023) via its public cellxgene API: endothelial nuclei x program genes."""

import sys, os, pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import cta_api as A
from endothelial_gene_sets import GENES

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
o = pd.read_parquet(f"{W}/data/census/cta_heart_obs.parquet")
names = list(A.var("name_0"))
have = [g for g in GENES if g in names]
print("missing", set(GENES) - set(have))
X = {}
for i in range(0, len(have), 30):
    cols, idx = A.genes(have[i : i + 30])
    for j, c in zip(idx, cols):
        X[names[j]] = c
X = pd.DataFrame(X)
X.index = o.index
X.to_parquet(f"{W}/data/census/cta_heart_genes_lognorm.parquet")
print(X.shape)
