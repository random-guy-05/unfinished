# Pull endothelial nuclei from healthy (and DCM) heart atlases in CELLxGENE Census
import cellxgene_census as cc, pandas as pd
c=cc.open_soma(census_version="2025-11-08")
o=pd.read_parquet('data/census/heart_obs_all.parquet')
DS={'reichart':'1062c0f2-2a44-4cf9-a7c8-b5ed58b4728d','hca':'572f3f3e-d3e4-4d13-8e2b-88215e508481','gtex':'4ed927e9-c099-49af-b8ce-a2652d069333'}
for k,d in DS.items():
    vf=f"dataset_id == '{d}' and tissue in ['heart left ventricle','apex of heart','anterior wall of left ventricle']"
    obs=c["census_data"]["homo_sapiens"].obs.read(value_filter=vf,column_names=["cell_type"]).concat().to_pandas()
    print(k, obs.cell_type.value_counts().head(12).to_dict(), flush=True)
    ec_types=[t for t in obs.cell_type.unique() if 'endothelial' in t and 'lymph' not in t and 'endocard' not in t]
    vf2=vf+f" and cell_type in {ec_types}"
    a=cc.get_anndata(c,organism="Homo sapiens",obs_value_filter=vf2,column_names={"obs":["dataset_id","donor_id","disease","tissue","assay","cell_type","sex","development_stage","suspension_type"]})
    a.var.index=a.var.feature_name.astype(str); a.var.index.name=None
    a.write_h5ad(f'data/census/ctrl_{k}_ec.h5ad'); print(k,'saved',a.shape,a.obs.disease.value_counts().to_dict(),flush=True)
