"""site/data.json + grants.json for the atrial fibrillation continuation of F31HL168956."""
import json, os, datetime, pandas as pd
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
old=json.load(open(f'{W}/data/analysis/site_data_covid_version.json'))
cf=old['cf']; F=old['funnel'][:3]
F+= [{'n':3,'label':'have an aim that public data can test today (we read all 43 abstracts)'},{'n':1,'label':'continued here: a UC Davis fellowship on what starts atrial fibrillation'}]
c=pd.read_csv(f'{W}/data/cardio_disrupted_all.csv').drop_duplicates('Award ID').set_index('Award ID')
r=c.loc['HL168956']
chosen={'id':'HL168956','code':'F31','title':'Mechanisms Underpinning Afterload-Induced Atrial Fibrillation','pi':'Daphne A. Diloretto (predoctoral fellow)','org':'University of California, Davis',
 'mechanism':'F31 predoctoral fellowship to promote diversity (NHLBI)','start':r['Project Start Date'],'end_planned':r['Project End Date (Original)'],'disrupted':r['Earliest Disruption'],
 'obligated':float(r['Funds Obligated Before Disruption']),'spent':float(r['Funds Spent Before Disruption']),'left':float(r['Funds Remaining Before Disruption']),
 'reporter':r['RePORTER'],'papers':6}
def L(i): 
    x=c.loc[i]; return x['Grant Title'], str(x['Grantee Organization']).title().replace(' At ',' at ').replace(' Of ',' of '), float(x['Funds Remaining Before Disruption'] or 0), x['Activity Code']
cands=[('HL168956','Yes','Chosen. Its premise, which cells carry NLRP3 and whether it rises in AF, can be tested in 147 public human atria.'),
 ('CA260513','Yes','Tried first: COVID heart endothelium in 27 autopsy hearts. The signal traced to autopsy tissue handling, not COVID.'),
 ('MD019298','Partly','Drive-time access to adult congenital heart centers in Texas from public census and provider data; surveys and the care model need the team.'),
 ('AG075327','Partly','A biological-age proxy from NHANES; the study cohorts are controlled-access.'),
 ('HG013773','Partly','Clopidogrel-resistance allele frequencies in public genomes; patient genotypes are controlled.'),
 ('HL176055','Partly','Estrogen receptor in aortic smooth muscle by sex and age, from public aorta atlases; the award had ended.'),
 ('HL144928','No','Smartphone biomarker device; needs the hardware.'),('HL177518','No','New prospective cohort.'),('HD107609','No','New prospective cohort.'),
 ('MD019279','No','Community intervention.'),('MD014722','No','Behavioural trial.'),('HL172608','No','Needs restricted New York hospital discharge data.'),
 ('HL163871','No','Mouse wet lab.'),('HL164760','No','Interviews and controlled cohorts.'),('HL172263','No','Training program.')]
orph=[]
for i,can,why in cands:
    t,o,left,code=L(i); orph.append({'id':i,'code':code,'title':t,'org':o,'left':left,'can':can,'why':why})
A={}
for n in ['ellinor','carebank','periheart','hulsmans']: A[n]=json.load(open(f'{W}/data/analysis/af_{n}.json'))
lab={'ellinor':'Left atria, AF vs none (Ellinor lab, 2024)','carebank':'Right atria, CAREBANK cohort','periheart':'Right atria, PERIHEART cohort','hulsmans':'Left atria, whole cells (Hulsmans 2023)'}
share={n:A[n]['share']['NLRP3'] for n in A}; share_il1b={n:A[n]['share']['IL1B'] for n in A}
amb={n:A[n]['ambient_by_ct'] for n in ['ellinor','carebank','periheart']}
xs=[]
for n in ['ellinor','carebank','periheart']:
    for d in A[n]['donor_table']:
        row={'a':n}
        for g in ['NLRP3','IL1B','PYCARD','CASP1','GSDMD','IL18']:
            if f'xs|{g}' in d: row[g]=d[f'xs|{g}']
        if len(row)>1: xs.append(row)
el=[{'grp':d['grp'],'mac':d.get('NLRP3|Macrophage'),'cm':d.get('NLRP3|Cardiomyocyte'),'fb':d.get('NLRP3|Fibroblast')} for d in A['ellinor']['donor_table']]
SP=json.load(open(f'{W}/data/analysis/spatial_nlrp3.json'))
secs=[x for x in SP['sections'] if x.get('NLRP3')]
D={'funnel':F,'cf':cf,'orphans':orph,'chosen':chosen,
   'af':{'labels':lab,'n':{k:{'units':v['nuclei'],'donors':v['donors'],'kind':list(v['suspension'])[0],'groups':v['groups']} for k,v in A.items()},
         'share':share,'share_il1b':share_il1b,'amb':amb,'xs':xs,'ellinor_donors':el,'tests':A['ellinor']['af_tests'],'tests_hulsmans':A['hulsmans']['af_tests'],
         'comp':{'ellinor':A['ellinor']['composition'],'hulsmans':A['hulsmans']['composition']},
         'loc':{n:A[n]['loc']['NLRP3'] for n in A},'cell_share':{n:A[n]['cell_share'] for n in A},
         'spatial':{'sections':[{'name':x['name'],'set':x['set'],'spots':x['spots'],'umis':x['NLRP3']['umis'],'rr':{k:x['NLRP3'][k] for k in ['Macrophage','Heart muscle','Fibrosis']},'il1b':({k:x['IL1B'][k] for k in ['Macrophage','Heart muscle','Fibrosis']} if x.get('IL1B') else None),'mac':x['nlrp3_mac_rich'],'mus':x['nlrp3_muscle_rich'],'c2l':x.get('c2l')} for x in secs],'n_all':len(SP['sections']),'n_healthy_all':sum(1 for x in SP['sections'] if x['set'].startswith('Healthy')),'maps':SP['maps']},
         'total_units':sum(v['nuclei'] for v in A.values()),'total_donors':sum(v['donors'] for v in A.values())},
   'built':datetime.date.today().isoformat()}
json.dump(D,open(f'{W}/site/data.json','w'),separators=(',',':'))
G=json.load(open(f'{W}/site/grants.json'))
if not any(g['id']=='HL168956' for g in G):
    G.append({'id':'HL168956','code':'F31','title':chosen['title'],'org':'UNIVERSITY OF CALIFORNIA AT DAVIS','left':chosen['left'],'orphan':True,'cardio':True,'pmid':6,'geo':0})
json.dump(G,open(f'{W}/site/grants.json','w'),separators=(',',':'))
print(D['af']['total_units'],D['af']['total_donors'],len(xs),len(el)); print({n:round(share[n].get('Macrophage',0),1) for n in share})
print([t for t in D['af']['tests'] if t['gene']=='NLRP3'])
