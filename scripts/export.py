"""Rebuild the broader candidate list from the original NIH export and scored grants."""
import json
import math
import pandas as pd

raw = pd.read_csv('data/nih-grants-all.csv')
num = lambda x: None if x is None or (isinstance(x, float) and math.isnan(x)) else float(x)
d = pd.read_pickle('data/scored.pkl')
u = raw.drop_duplicates('Award ID').set_index('Award ID')
txt = (u['Grant Title'].fillna('') + ' ' + u['Grant Abstract'].fillna('')).str.lower()
hw = txt.str.count(r'\b(?:heart|cardiac|cardio\w*|cardiomyocyte\w*|myocard\w*|coronary|arrhythm\w*|atrial|ventricul\w*|cardiomyopath\w*)\b')
cardio = (hw >= 3) | u['Spending Categories'].fillna('').str.contains('Cardiovascular|Heart Disease')
rows = [{'id': r['Award ID'], 'code': r['Activity Code'], 'title': r['Grant Title'], 'org': str(r['Grantee Organization']).title(),
         'left': num(r['Funds Remaining Before Disruption']), 'orphan': bool(r.orphaned), 'cardio': bool(cardio.get(r['Award ID'], False)),
         'pmid': None if pd.isna(r.get('n_pmid')) else int(r.n_pmid), 'geo': None if pd.isna(r.get('n_geo')) else int(r.n_geo)} for _, r in d.iterrows()]
open('site/grants.json', 'w').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in rows) + '\n]')
print(len(rows), 'candidates written to site/grants.json')
