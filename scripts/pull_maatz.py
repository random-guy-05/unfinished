"""Pull Maatz et al. 2025 (Nat Cardiovasc Res) LV snRNA-seq from CZ CELLxGENE Census: all-cell metadata + endothelial counts."""
import cellxgene_census, os
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DS = 'fe7aae33-6f7c-41a5-8d29-9996a9ddf1ab'
with cellxgene_census.open_soma(census_version="2025-11-08") as c:
    hs = c['census_data']['homo_sapiens']
    obs = hs.obs.read(value_filter=f"dataset_id == '{DS}'").concat().to_pandas()
    obs.to_parquet(f'{W}/data/census/maatz_obs.parquet')
    ec = cellxgene_census.get_anndata(c, 'Homo sapiens', obs_value_filter=f"dataset_id == '{DS}' and cell_type == 'cardiac endothelial cell'",
                                      var_column_names=['feature_id', 'feature_name'])
ec.var_names = ec.var['feature_name'].astype(str).values; ec.var.index.name = None; ec.var_names_make_unique()
ec.write_h5ad(f'{W}/data/census/maatz_endothelial.h5ad', compression='gzip')
print(obs.shape, ec.shape)
