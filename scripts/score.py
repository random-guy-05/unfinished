"""Merge Grant Witness + RePORTER + NCBI links; decide which grants are truly orphaned and have public data."""
import pandas as pd, json, re
d=pd.read_csv('data/nih-grants-all.csv')
d=d[(d['Current Status']=='Disrupted')&~d['Activity Code'].str.match(r'^(T|F|K|R25|R13|D43)')].drop_duplicates('Award ID').copy()
L=json.load(open('data/link_cache.json')); R=json.load(open('data/reporter_cache.json'))
txt=(d['Grant Title'].fillna('')+' '+d['Grant Abstract'].fillna('')).str.lower()
d['cardiac']=txt.str.contains(r'\b(?:heart|cardiac|cardiomyocyte|myocard\w*|congenital heart)\b')
d['dev']=txt.str.contains(r'\b(?:embryo\w*|organogenesis|morphogenesis|congenital|birth defect\w*|fetal|organoid\w*|gastrulation|neural crest)\b')
d['omics_aim']=txt.str.contains(r'single[- ]cell|scrna|snrna|rna[- ]seq|transcriptom|atac|spatial')
d['supplement_only']=d['Most Recent Full Award Number'].str.startswith('3')
def parent(a):
    rs=R.get(a)
    if rs is None: return pd.Series({'reporter':False})
    base=[r for r in rs if not str(r['project_num']).startswith('3')]
    fy=max([r['fiscal_year'] for r in base],default=None)
    act=any(r.get('is_active') for r in base)
    pi=(rs[0].get('contact_pi_name') or '').strip() if rs else ''
    return pd.Series({'reporter':True,'parent_last_fy':fy,'parent_active':act,'pi':pi})
d=d.join(d['Award ID'].apply(parent))
def links(a):
    v=L.get(a)
    if v is None: return pd.Series({'linked':False})
    return pd.Series({'linked':True,'n_pmid':len(v['pmids']),'n_geo':len(set(v['gds'])|set(v['gds_text'])),'n_sra':len(v['sra'])})
d=d.join(d['Award ID'].apply(links))
d['orphaned']=(d['parent_active']==False)
d.to_pickle('data/scored.pkl')
k=d[d.linked==True]
print('linked',len(k),'| with GEO',(k.n_geo>0).sum(),'| reporter checked',(d.reporter==True).sum(),'| orphaned',d.orphaned.sum(),'| parent still active',(d.parent_active==True).sum())
