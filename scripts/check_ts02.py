"""Is the CZ Biohub control heart (TS02 = Tabula Sapiens donor) low in flow/BMP genes because of the donor or the processing?
Compare Tabula Sapiens' own heart endothelial cells (Census) by donor and suspension type."""

import cellxgene_census as cc, numpy as np, pandas as pd

G = ["KLF2", "KLF4", "ID1", "ID3", "KANK3", "RGCC", "PECAM1"]
c = cc.open_soma(census_version="2025-11-08")
a = cc.get_anndata(
    c,
    "Homo sapiens",
    obs_value_filter="dataset_id == '5a11f879-d1ef-458a-910c-9b0bdfca5ebf' and tissue_general == 'heart'",
    column_names={"obs": ["donor_id", "tissue", "assay", "suspension_type", "cell_type"]},
)
a.var.index = a.var.feature_name.astype(str)
a.var_names_make_unique()
a = a[a.obs.assay.astype(str).str.contains("10x")]
tot = np.asarray(a.X.sum(1)).ravel()
X = a[:, G].X.toarray() / tot[:, None] * 1e4
df = pd.DataFrame(X, columns=G)
df["donor"] = a.obs.donor_id.astype(str).values
df["susp"] = a.obs.suspension_type.astype(str).values
df["tissue"] = a.obs.tissue.astype(str).values
out = np.log1p(df.groupby(["donor", "susp"]).mean(numeric_only=True))
out["n"] = df.groupby(["donor", "susp"]).size()
print(out.round(2))
print(df.groupby(["donor", "tissue"]).size())
out.to_csv("data/analysis/tabula_sapiens_heart_ec.csv")
