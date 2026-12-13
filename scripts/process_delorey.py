"""Delorey et al. 2021 (GSE171668) COVID-19 autopsy hearts: CellBender counts -> QC -> lineage clusters -> endothelial pseudobulk per donor."""
import scanpy as sc, anndata as ad, pandas as pd, numpy as np, glob, os, re, warnings, scipy.sparse as sp
warnings.filterwarnings('ignore')
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
meta=[]
for line in open(f'{W}/data/geo/GSE171668_samples.soft')  # GEO SOFT sample records for GSE171668 (see README).read().split('^SAMPLE')[1:]:
    if 'tissue: heart' in line and 'cellbender counts' in line:
        sid=re.search(r'sampleID: (\S+)',line).group(1); don=re.search(r'donor: (D\d+)',line).group(1); meta.append((sid,don))
meta=dict(meta)
As=[]
for f in sorted(glob.glob(f'{W}/data/geo/GSE171668_heart/*.h5')):
    sid=re.search(r'GSM\d+_(.+?)_out',f).group(1)
    a=sc.read_10x_h5(f); a.var_names_make_unique()
    vir=a.var_names.str.startswith('SARSCoV2') | a.var_names.str.startswith('GRCh38premrna_SARS')
    a.obs['viral_umi']=np.asarray(a[:,vir].X.sum(1)).ravel()
    a=a[:,~vir].copy()
    a.var_names=[v.replace('GRCh38premrna_','') for v in a.var_names]; a.var_names_make_unique()
    a.obs['sample']=sid; a.obs['donor']=meta[sid]; a.obs_names=[f'{sid}_{b}' for b in a.obs_names]
    As.append(a)
A=ad.concat(As,join='inner'); A.var_names_make_unique()
A.var['mt']=A.var_names.str.startswith('MT-')
sc.pp.calculate_qc_metrics(A,qc_vars=['mt'],inplace=True,percent_top=None,log1p=False)
print('raw',A.shape)
A=A[(A.obs.n_genes_by_counts>=300)&(A.obs.pct_counts_mt<5)].copy(); print('qc',A.shape)
A.layers['counts']=A.X.copy()
sc.pp.normalize_total(A,target_sum=1e4); sc.pp.log1p(A)
sc.pp.highly_variable_genes(A,n_top_genes=3000,batch_key='sample')
sc.pp.pca(A,n_comps=30,mask_var='highly_variable'); sc.pp.neighbors(A); sc.tl.leiden(A,resolution=1.0,flavor='igraph',n_iterations=2)
L={'Endothelial':['PECAM1','VWF','CDH5','EGFL7','FLT1','ERG'],'Cardiomyocyte':['TTN','MYH7','RYR2','TNNT2'],'Fibroblast':['DCN','LUM','COL1A2','ABCA8'],
   'Pericyte':['RGS5','PDGFRB','KCNJ8','ABCC9'],'Smooth muscle':['MYH11','ACTA2','DES'],'Myeloid':['CD163','F13A1','MRC1','LYVE1'],'Lymphoid':['PTPRC','CD3E','IL7R','NKG7'],
   'Lymphatic':['PROX1','CCL21','TFF3','MMRN1'],'Adipocyte':['ADIPOQ','PLIN1'],'Neural':['NRXN1','PLP1'],'Endocardial':['NPR3','SMOC1','PLVAP']}
for k,g in L.items(): sc.tl.score_genes(A,[x for x in g if x in A.var_names],score_name='s_'+k)
S=A.obs.groupby('leiden')[[c for c in A.obs if c.startswith('s_')]].mean()
lab=S.idxmax(1).str[2:]
# lymphatic guard: endothelial cluster with high lymphatic score -> lymphatic
for cl in lab.index:
    if lab[cl]=='Endothelial' and S.loc[cl,'s_Lymphatic']>0.5*S.loc[cl,'s_Endothelial']: lab[cl]='Lymphatic'
A.obs['lineage']=A.obs.leiden.map(lab).astype(str)
print(pd.crosstab(A.obs.leiden,A.obs.lineage).idxmax(1).to_dict())
print(A.obs.lineage.value_counts().to_dict())
comp=pd.crosstab(A.obs.donor,A.obs.lineage); comp.to_csv(f'{W}/data/analysis/delorey_composition.csv')
vir=A.obs.groupby('donor').agg(viral_umi=('viral_umi','sum'),total=('total_counts','sum'),nuclei=('viral_umi','size'))
vir['viral_per_million']=vir.viral_umi/vir.total*1e6; vir.to_csv(f'{W}/data/analysis/delorey_viral.csv'); print(vir)
E=A[A.obs.lineage=='Endothelial'].copy()
E.X=E.layers['counts']; del E.layers['counts']
E.write_h5ad(f'{W}/data/geo/delorey_heart_ec.h5ad')
A.obs[['sample','donor','lineage','leiden','total_counts','n_genes_by_counts','viral_umi']].to_csv(f'{W}/data/analysis/delorey_obs.csv.gz')
print('EC per donor',E.obs.donor.value_counts().to_dict())
