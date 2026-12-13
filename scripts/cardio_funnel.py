"""Cardiology slice of the Grant Witness NIH table: restoration rate, orphan status, papers, own data."""
import pandas as pd, json, re
raw = pd.read_csv('data/nih-grants-all.csv')
u = raw.drop_duplicates('Award ID').copy()
txt = (u['Grant Title'].fillna('') + ' ' + u['Grant Abstract'].fillna('')).str.lower()
hw = txt.str.count(r'\b(?:heart|cardiac|cardio\w*|cardiomyocyte\w*|myocard\w*|coronary|arrhythm\w*|atrial|ventricul\w*|cardiomyopath\w*)\b')
u['cardio'] = (hw >= 3) | u['Spending Categories'].fillna('').str.contains('Cardiovascular|Heart Disease')
res = u['Activity Code'].str.match(r'^(T|F|K|R25|R13|D43)') == False
d = pd.read_pickle('data/scored.pkl').set_index('Award ID')
P = json.load(open('data/provenance.json'))
c_all = u[u.cardio]; c_dis = c_all[c_all['Current Status'] == 'Disrupted']; c_res = c_dis[res[c_dis.index]]
orph = [a for a in c_res['Award ID'] if a in d.index and d.loc[a, 'orphaned'] == True]
pap = [a for a in orph if (d.loc[a, 'n_pmid'] or 0) > 0]
geo = [a for a in orph if (d.loc[a, 'n_geo'] or 0) > 0]
own = [a for a in geo if P.get(a, {}).get('own', 0) > 0]
out = {'all_nih': int(len(u)), 'all_still_cut_pct': round(100 * (u['Current Status'] == 'Disrupted').mean(), 1),
       'cardio_all': int(len(c_all)), 'cardio_still_cut': int(len(c_dis)), 'cardio_still_cut_pct': round(100 * len(c_dis) / len(c_all), 1),
       'cardio_research_still_cut': int(len(c_res)), 'cardio_orphaned': len(orph), 'cardio_orphaned_papers': len(pap), 'cardio_orphaned_geo': len(geo), 'cardio_orphaned_own': len(own),
       'orphans': [{'id': a, 'code': d.loc[a, 'Activity Code'], 'title': d.loc[a, 'Grant Title'], 'org': str(d.loc[a, 'Grantee Organization']).title(),
                    'pi': str(d.loc[a, 'pi']).title(), 'left': float(d.loc[a, 'Funds Remaining Before Disruption'] or 0), 'pmid': int(d.loc[a, 'n_pmid'] or 0), 'geo': int(d.loc[a, 'n_geo'] or 0),
                    'own': int(P.get(a, {}).get('own', 0))} for a in orph]}
json.dump(out, open('data/analysis/cardio_funnel.json', 'w'), indent=1)
print({k: v for k, v in out.items() if k != 'orphans'})
for o in out['orphans']: print(o['id'], o['code'], o['pmid'], o['geo'], o['own'], round(o['left']), o['title'][:90])
