"""Write site/grants.json: one record per still-disrupted research grant."""
import pandas as pd, json, os, math
d=pd.read_pickle('data/scored.pkl')
os.makedirs('site',exist_ok=True)
def num(x):
    try: x=float(x); return None if math.isnan(x) else round(x)
    except: return None
rows=[]
for _,r in d.iterrows():
    rows.append({'id':r['Award ID'],'code':r['Activity Code'],'title':r['Grant Title'],'org':r['Grantee Organization'],'pi':(r.get('pi') or '') if isinstance(r.get('pi'),str) else '',
      'inst':r['Institute'],'state':r['Grantee State'],'start':str(r['Project Start Date'])[:10],'disrupted':str(r['Earliest Disruption'])[:10],
      'spent':num(r['Funds Spent Before Disruption']),'left':num(r['Funds Remaining Before Disruption']),
      'orphan':bool(r['orphaned']),'supp':bool(r['supplement_only']),'cardiac':bool(r['cardiac']),'dev':bool(r['dev']),'omics':bool(r['omics_aim']),
      'pmid':num(r.get('n_pmid')),'geo':num(r.get('n_geo')),'sra':num(r.get('n_sra')),'linked':bool(r.get('linked')==True)})
with open('site/grants.json','w') as f:
    f.write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in rows)+'\n]')
print(len(rows),'written', os.path.getsize('site/grants.json'))
