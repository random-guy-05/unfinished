import scanpy as sc, anndata as ad, pandas as pd, numpy as np, glob, os, warnings; warnings.filterwarnings('ignore')
G='data/geo/GSE266988'; ads=[]
for m in sorted(glob.glob(f'{G}/*_matrix.mtx.gz')):
    pre=m.replace('matrix.mtx.gz',''); a=sc.read_mtx(m).T
    f=pd.read_csv(pre+'features.tsv.gz',sep='\t',header=None); b=pd.read_csv(pre+'barcodes.tsv.gz',sep='\t',header=None)
    a.var_names=f[1].values; a.var_names_make_unique(); lab=os.path.basename(pre).split('_',1)[1].rstrip('_')
    a.obs_names=[lab+'_'+x for x in b[0]]; a.obs['label']=lab; ads.append(a)
A=ad.concat(ads,join='inner'); A.var['mt']=A.var_names.str.startswith('mt-')
sc.pp.calculate_qc_metrics(A,qc_vars=['mt'],inplace=True,percent_top=None,log1p=False)
print(A.obs.groupby('label')[['n_genes_by_counts','total_counts','pct_counts_mt']].median())
print('pass QC (>=500 genes, mt<15):',A.obs.assign(p=(A.obs.n_genes_by_counts>=500)&(A.obs.pct_counts_mt<15)).groupby('label').p.mean().round(2).to_dict())
print('pass QC (>=200 genes, mt<20):',A.obs.assign(p=(A.obs.n_genes_by_counts>=200)&(A.obs.pct_counts_mt<20)).groupby('label').p.mean().round(2).to_dict())
A=A[(A.obs.n_genes_by_counts>=300)&(A.obs.pct_counts_mt<20)].copy()
sc.pp.normalize_total(A,target_sum=1e4); sc.pp.log1p(A)
sc.pp.highly_variable_genes(A,n_top_genes=2000,batch_key='label'); sc.pp.pca(A,n_comps=30); sc.pp.neighbors(A,n_neighbors=20); sc.tl.leiden(A,resolution=0.8,flavor='igraph',n_iterations=2); sc.tl.umap(A)
g=['Pecam1','Cdh5','Ptprc','Epcam','Col1a1','Car4','Apln','Ednrb','Tbx2','Gpihbp1','Aplnr','Plvap','Kit','Hpgd','Gja5','Vwf','Prox1','Mki67','Cdkn1a','Eda2r','Hmox1','Txnrd1','Xist','Ddx3y']
M=pd.DataFrame({x:np.asarray(A[:,x].X.mean(0)).ravel()[0] if False else None for x in []})
rows=[]
for c in sorted(A.obs.leiden.unique(),key=int):
    s=A[A.obs.leiden==c]; r={'cl':c,'n':s.n_obs}
    for x in g: r[x]=round(float(np.asarray(s[:,x].X.mean())),2)
    rows.append(r)
pd.set_option('display.width',300,'display.max_columns',40)
print(pd.DataFrame(rows).to_string(index=False))
print(pd.crosstab(A.obs.leiden,A.obs.label))
A.write_h5ad('data/analysis/explore.h5ad')
