import pandas as pd, re
d=pd.read_csv('data/nih-grants-all.csv')
d=d[d['Current Status']=='Disrupted'].copy()
txt=(d['Grant Title'].fillna('')+' '+d['Grant Abstract'].fillna('')+' '+d['Public Health Relevance'].fillna('')).str.lower()
topic={'cardiac':r'\b(heart|cardiac|cardiomyocyte|cardio\w*|congenital heart|hlhs|myocard\w*|valve)\b',
       'dev':r'\b(embryo\w*|developmental biology|organogenesis|morphogenesis|congenital|birth defect\w*|fetal|organoid\w*|gastrulation|neural crest)\b'}
data={'omics':r'(single[- ]cell|scrna|snrna|rna[- ]seq|transcriptom\w*|spatial transcript\w*|multiome|atac[- ]seq|chip[- ]seq|genomic\w*|sequencing)'}
for k,p in {**topic,**data}.items(): d[k]=txt.str.count(p)
d['wet_only']=d['Activity Code'].str.match(r'^(T|F|K|R25|R13|D43)')
c=d[((d.cardiac>0)|(d.dev>0))&(d.omics>0)&(~d.wet_only)].copy()
c['score']=c.cardiac.clip(0,5)+c.dev.clip(0,5)+c.omics.clip(0,5)*2
c=c.sort_values('score',ascending=False)
print(len(d),'disrupted;',len(c),'candidates')
cols=['Award ID','Activity Code','Detailed Status','Grant Title','Project Start Date','Funds Spent Before Disruption','Institute','Grantee Organization','cardiac','dev','omics','score']
c[cols+['Most Recent Full Award Number','Grant Abstract','RePORTER']].to_csv('data/candidates.csv',index=False)
pd.set_option('display.width',250,'display.max_colwidth',70)
print(c[cols].head(40).to_string(index=False))
