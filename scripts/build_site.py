"""Assemble site/data.json (funnel, ranked candidates, chosen grant, analysis results) and site/grants.json."""
import pandas as pd, json, os, math, re
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(W)
raw = pd.read_csv('data/nih-grants-all.csv')
d = pd.read_pickle('data/scored.pkl')
L = json.load(open('data/link_cache.json'))
spend = raw.drop_duplicates('Award ID').set_index('Award ID')['Spending Categories'].fillna('')
d['spend'] = d['Award ID'].map(spend)
def num(x):
    try:
        x = float(x); return None if math.isnan(x) else x
    except Exception: return None

dis = raw[raw['Current Status'] == 'Disrupted']
research = d
orph = d[d.orphaned == True]
orph_linked = orph[orph.linked == True]
funnel = [
    {'n': int(raw['Award ID'].nunique()), 'label': 'NIH grants frozen or terminated since early 2025, tracked by Grant Witness'},
    {'n': int(dis['Award ID'].nunique()), 'label': 'still disrupted today (the rest were reinstated or unfrozen)'},
    {'n': int(research['Award ID'].nunique()), 'label': 'research grants (training, fellowship and conference awards set aside)'},
    {'n': int(len(orph)), 'label': 'truly orphaned: no other active award under the same project in NIH RePORTER'},
    {'n': int((orph_linked.n_pmid > 0).sum()), 'label': 'have papers in PubMed that cite the grant'},
    {'n': int((orph_linked.n_geo > 0).sum()), 'label': 'have datasets in GEO linked to those papers'},
    {'n': sum(1 for v in json.load(open('data/provenance.json')).values() if v['own'] > 0), 'label': "include the grant team's own datasets (PI listed as a GEO contributor)"},
    {'n': sum(1 for v in json.load(open('data/provenance.json')).values() if v['own_sc'] > 0), 'label': 'include the team\'s own single-cell data, rich enough to ask new questions'},
    {'n': 1, 'label': 'chosen to continue first'},
]
coverage = {'orphaned': int(len(orph)), 'orphaned_linked': int(len(orph_linked)), 'research_linked': int((d.linked == True).sum())}

# transparent ranking of orphaned grants with public data
c = orph_linked[orph_linked.n_geo > 0].copy()
fit_re = r'Pediatric|Perinatal|Preterm|Congenital|Heart|Cardiovascular|Lung|Birth Defects|Rare Diseases'
P = json.load(open('data/provenance.json'))
c['own'] = c['Award ID'].map(lambda a: P.get(a, {}).get('own', 0)); c['own_sc'] = c['Award ID'].map(lambda a: P.get(a, {}).get('own_sc', 0))
c['s_data'] = (c.own.clip(upper=4) / 4 * 30).round(1)
c['s_omics'] = (c.own_sc > 0).astype(int) * 20
c['s_fit'] = (c.spend.str.contains(fit_re) | c.cardiac | c.dev).astype(int) * 20
c['s_career'] = c['Activity Code'].isin(['R00', 'K99', 'DP2', 'R21']).astype(int) * 10
c['s_left'] = (c['Funds Remaining Before Disruption'].fillna(0).clip(upper=500000) / 500000 * 15).round(1)
c['score'] = c[['s_data', 's_omics', 's_fit', 's_career', 's_left']].sum(1).round(1)
c = c.sort_values('score', ascending=False)
cand = [{'id': r['Award ID'], 'code': r['Activity Code'], 'title': r['Grant Title'], 'org': r['Grantee Organization'].title(),
         'pi': (r['pi'] or '').title() if isinstance(r['pi'], str) else '', 'geo': int(r.n_geo), 'own': int(r.own), 'own_sc': int(r.own_sc), 'pmid': int(r.n_pmid),
         'left': num(r['Funds Remaining Before Disruption']), 'score': r.score,
         'parts': {"Team's own public datasets": r.s_data, 'Own single-cell data': r.s_omics, 'Pediatric / cardiopulmonary fit': r.s_fit, 'Early-career award': r.s_career, 'Work left unfunded': r.s_left}}
        for _, r in c.iterrows()]

g = raw[raw['Award ID'] == 'HL155845'].iloc[0]
chosen = {'id': 'R00HL155845', 'title': g['Grant Title'], 'pi': 'Lisandra Vila Ellis, MD', 'org': 'Northwestern University',
          'mechanism': 'R00 (independent phase of a K99/R00 early-career award)', 'institute': g['Institute'],
          'start': g['Project Start Date'], 'end_planned': g['Project End Date (Original)'], 'disrupted': g['Earliest Disruption'],
          'obligated': num(g['Funds Obligated Before Disruption']), 'spent': num(g['Funds Spent Before Disruption']), 'left': num(g['Funds Remaining Before Disruption']),
          'reporter': g['RePORTER'], 'categories': g['Spending Categories'],
          'datasets': [
              {'acc': 'GSE266988', 'what': 'Whole-lung scRNA-seq, neonatal hyperoxia vs room air, WT / p53 null / endothelial p53 KO', 'paper': 'JCI Insight 2025 (PMID 40763040)', 'used': True},
              {'acc': 'GSE209664', 'what': 'Whole-lung scRNA-seq at P14, hyperoxia vs room air, 3 female + 3 male mice per arm', 'paper': 'AJP Lung 2023 (PMID 36537711)', 'used': True},
              {'acc': 'GSE264623', 'what': 'Developing chicken lung scRNA-seq + multiome', 'paper': 'Development 2025 (PMID 40177910)', 'used': False},
              {'acc': 'GSE124323', 'what': 'Lung endothelial scRNA-seq, Vegfa deletion (founding Car4 EC paper)', 'paper': 'Dev Cell 2020 (PMID 32059772)', 'used': False}]}
A = json.load(open('data/analysis/gse266988_results.json'))
B = json.load(open('data/analysis/gse209664_results.json')) if os.path.exists('data/analysis/gse209664_results.json') else None
json.dump({'funnel': funnel, 'coverage': coverage, 'candidates': cand, 'chosen': chosen, 'a': A, 'b': B,
           'built': pd.Timestamp.now().strftime('%Y-%m-%d')}, open('site/data.json', 'w'), default=str)

rows = []
for _, r in d.iterrows():
    rows.append({'id': r['Award ID'], 'code': r['Activity Code'], 'title': r['Grant Title'], 'org': str(r['Grantee Organization']).title(),
                 'inst': str(r['Institute']).replace('National Institute of ', 'NI ').replace('National ', ''), 'left': num(r['Funds Remaining Before Disruption']),
                 'orphan': bool(r.orphaned), 'pmid': None if pd.isna(r.get('n_pmid')) else int(r.n_pmid), 'geo': None if pd.isna(r.get('n_geo')) else int(r.n_geo),
                 'sra': None if pd.isna(r.get('n_sra')) else int(r.n_sra)})
with open('site/grants.json', 'w') as f:
    f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in rows) + '\n]')
print(json.dumps(funnel, indent=1)); print(coverage); print([(x['id'], x['score']) for x in cand[:10]])
