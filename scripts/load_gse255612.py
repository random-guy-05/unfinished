"""GSE255612 (Ellinor lab, Nat Commun 2024): 34 human left atria, 18 AF / 16 control. Matrix -> h5ad with author metadata (subset to genes of interest + totals)."""

import os, sys, numpy as np, pandas as pd, scipy.io, anndata as ad

sys.path.insert(0, os.path.dirname(__file__))
from af_genes import GENES

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = f"{W}/data/geo/GSE255612"
m = pd.read_csv(
    f"{D}/GSE255612_AF_snRNA_MetaData.txt.gz", sep="\t", skiprows=[1], low_memory=False
).set_index("NAME")
g = pd.read_csv(
    f"{D}/GSE255612_AF_snRNA_Processed_Expression_Matrix_genes_final.tsv.gz", sep="\t", header=None
)
b = pd.read_csv(
    f"{D}/GSE255612_AF_snRNA_Processed_Expression_Matrix_barcodes_V1.tsv.gz", sep="\t", header=None
)[0]
X = scipy.io.mmread(f"{D}/GSE255612_AF_snRNA_Matrix_V1.mtx.gz").tocsr()
print(
    "matrix", X.shape, X.nnz, "dtype", X.dtype, "integer?", bool(np.all(np.mod(X.data[:100000], 1) == 0))
)
if X.shape[0] == len(g):
    X = X.T.tocsr()
tot = np.asarray(X.sum(1)).ravel()
names = g[1].astype(str).values
keep = [i for i, n in enumerate(names) if n in GENES]
a = ad.AnnData(
    X[:, keep].tocsc().tocsr(), obs=m.loc[b.values].copy(), var=pd.DataFrame(index=names[keep])
)
a.var_names_make_unique()
a.obs["total_counts"] = tot
for c in a.obs.columns:
    if a.obs[c].dtype == object:
        try:
            a.obs[c] = pd.to_numeric(a.obs[c])
        except Exception:
            a.obs[c] = a.obs[c].astype(str)
a.write_h5ad(f"{W}/data/geo/gse255612_genes.h5ad")
print(a)
