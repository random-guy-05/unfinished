"""Update site/data.json with the acute-COVID autopsy heart continuation of U01CA260513 Aim 3."""
import json, os, datetime, numpy as np, pandas as pd
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=json.load(open(f'{W}/site/data.json'))
P=pd.read_csv(f'{W}/data/analysis/covid_heart_donors.csv')
T=pd.read_csv(f'{W}/data/analysis/covid_heart_tests.csv'); Du=pd.read_csv(f'{W}/data/analysis/covid_heart_duration.csv')
GW=json.load(open(f'{W}/data/analysis/klf2_genomewide.json')); TS=pd.read_csv(f'{W}/data/analysis/tabula_sapiens_heart_ec.csv')
QK='Flow/BMP quiescence (KLF2, ID1, ID3, KANK3, RGCC)'
short={'Healthy · Reichart 2022':'Healthy donors · Reichart','Healthy · Heart Cell Atlas 2020':'Healthy donors · Heart Cell Atlas',
 'DCM · Reichart 2022':'Dilated cardiomyopathy','Postmortem · GTEx postmortem (Eraslan 2022)':'Postmortem, no COVID · GTEx',
 'Healthy · CZ Biohub control (TS02)':'Healthy · CZ Biohub lab (TS02)','COVID autopsy · Broad (Delorey 2021)':'COVID autopsy · Broad',
 'COVID autopsy · CZ Biohub (eLife 2023)':'COVID autopsy · CZ Biohub'}
P['c']=P.cohort.map(short)
r=lambda x:None if pd.isna(x) else round(float(x),3)
donors=[]
for _,row in P.iterrows():
    c=row.c; kind='covid' if 'COVID autopsy' in c else 'lab' if 'TS02' in c else 'dcm' if 'cardiomyopathy' in c else 'pm' if 'Postmortem' in c else 'h'
    donors.append({'c':c,'kind':kind,'n_ec':int(row.n_ec),'KLF2':r(row.KLF2),'q':r(row[QK]),'prog':r(row['KLF2/4 protective program']),'days':r(row.days_ill)})
tests=[{'covid':short[t.covid],'cmp':short[t.comparator],'var':t['var'],'n1':int(t.n_covid),'n2':int(t.n_cmp),'diff':r(t['diff']),'p':float(f"{t.p:.2g}"),'p_bh':None if pd.isna(t.p_bh) else float(f"{t.p_bh:.2g}")} for _,t in T.iterrows()]
dur=[{'cohort':d.cohort,'var':d['var'],'n':int(d.n),'rho':r(d.rho),'p':float(f"{d.p:.2g}")} for _,d in Du.iterrows()]
ts=TS.set_index('donor').loc['TSP2']; lab=P[P.cohort.str.contains('TS02')].iloc[0]
cz=P[P.cohort.str.contains('CZ Biohub \\(eLife')]; hl=P[P.cohort.isin(['Healthy · Reichart 2022','Healthy · Heart Cell Atlas 2020'])]
same=[{'gene':g,'tsp':r(ts[g]),'cz':r(lab[g]),'covid':r(cz[g].mean()),'healthy':r(hl[g].mean())} for g in ['KLF2','ID1','ID3','RGCC']]
counts=P.groupby('c').agg(donors=('n_ec','size'),ec=('n_ec','sum')).reset_index().to_dict('records')
D['a']={'counts':counts,'donors':donors,'tests':tests,'duration':dur,'same_donor':same,
  'genomewide':{k:{'n_genes':v['n_genes'],'klf2_lfc':r(v['klf2_lfc']),'pct':r(v['klf2_percentile'])} for k,v in GW.items()},
  'covid_donors':int(P.c.str.startswith('COVID').sum()),'covid_ec':int(P[P.c.str.startswith('COVID')].n_ec.sum()),
  'cmp_donors':int((~P.c.str.startswith('COVID')).sum()),'census':'2025-11-08'}
for o in D['orphans']:
    if o['id']=='CA260513':
        o['why']='Aim 3 is single-cell profiling of COVID-damaged hearts; two public autopsy atlases (27 hearts) can stand in for it.'
D['built']=datetime.date.today().isoformat()
json.dump(D,open(f'{W}/site/data.json','w'),separators=(',',':'))
print(json.dumps(D['a']['counts'])); print(same); print(D['a']['genomewide'])
print([t for t in tests if t['var']==QK][:8])
print([d for d in dur if d['var'] in (QK,'KLF2')])
