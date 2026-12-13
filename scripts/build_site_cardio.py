"""site/data.json + site/grants.json for the cardiology version (chosen grant U01CA260513)."""
import pandas as pd, json, math, re
F = json.load(open('data/analysis/cardio_funnel.json')); M = json.load(open('data/analysis/maatz_results.json'))
raw = pd.read_csv('data/nih-grants-all.csv'); g = raw[raw['Award ID'] == 'CA260513'].iloc[0]
num = lambda x: None if x is None or (isinstance(x, float) and math.isnan(x)) else float(x)
funnel = [
 {'n': F['all_nih'], 'label': 'NIH grants frozen or terminated since early 2025 (Grant Witness)'},
 {'n': F['cardio_all'], 'label': 'are about the heart: cardiac terms throughout the abstract, or a cardiovascular spending category'},
 {'n': F['cardio_still_cut'], 'label': f"are still cut today; the other {100 - F['cardio_still_cut_pct']:.0f}% were reinstated or unfrozen"},
 {'n': F['cardio_research_still_cut'], 'label': 'are research awards (training and fellowship awards set aside)'},
 {'n': F['cardio_orphaned'], 'label': 'are orphaned: no other active award for the project in NIH RePORTER'},
 {'n': F['cardio_orphaned_papers'], 'label': 'left papers in PubMed'},
 {'n': F['cardio_orphaned_geo'], 'label': 'left datasets in GEO'},
 {'n': 1, 'label': "has an aim that other people's public data can continue"},
]
verdict = {
 'CA260513': ('Yes', 'Aim 3 is cardiac single-cell profiling; public LV single-nucleus data on post-COVID myocarditis appeared in 2025.'),
 'HL144928': ('No', 'Device engineering plus a 90-patient blood study at Duke.'),
 'MD019298': ('Partly', 'Mostly a training program; the research arm uses the Texas Birth Defects Registry, which is restricted.'),
 'AG075327': ('Partly', 'Cohort data on psychosocial traits and biological age sit in controlled-access repositories.'),
 'HG013773': ('Partly', 'Pharmacogenomic genotypes would need controlled access.'),
 'HL177518': ('No', 'Needs a new prospective clinical cohort.'), 'HD107609': ('No', 'Needs a new prospective clinical cohort.'),
 'MD019279': ('No', 'Community intervention study.'), 'HL172263': ('No', 'Research training program.'),
 'DK138411': ('No', 'Mouse adipose-tissue experiments.'), 'MD014722': ('No', 'Behavioural randomized trial.')}
orph = [dict(o, can=verdict.get(o['id'], ('?', ''))[0], why=verdict.get(o['id'], ('?', ''))[1]) for o in F['orphans']]
orph.sort(key=lambda o: ({'Yes': 0, 'Partly': 1, 'No': 2}.get(o['can'], 3), -o['left']))
chosen = {'id': 'U01CA260513', 'title': g['Grant Title'], 'pi': 'David A. Zidar', 'org': 'Case Western Reserve University',
          'mechanism': 'U01 cooperative agreement (NCI Serological Sciences Network, SeroNet)', 'start': g['Project Start Date'], 'end_planned': g['Project End Date (Original)'],
          'disrupted': g['Earliest Disruption'], 'obligated': num(g['Funds Obligated Before Disruption']), 'spent': num(g['Funds Spent Before Disruption']),
          'left': num(g['Funds Remaining Before Disruption']), 'reporter': g['RePORTER'], 'papers': 14}
# BH within the 5 programs for the key comparison
progs = list(M['sets'])
key = [t for t in M['tests'] if t['a'] == 'Post-COVID myocarditis' and t['b'] == 'Non-COVID myocarditis' and t['feature'] in progs]
ps = sorted([(t['p'], t['feature']) for t in key]); m = len(ps); adj = {}; prev = 1
for i, (p, f) in reversed(list(enumerate(ps, 1))): prev = min(prev, p * m / i); adj[f] = round(prev, 3)
for t in M['tests']:
    if t['a'] == 'Post-COVID myocarditis' and t['b'] == 'Non-COVID myocarditis' and t['feature'] in adj: t['p_bh'] = adj[t['feature']]
json.dump({'funnel': funnel, 'cf': {k: v for k, v in F.items() if k != 'orphans'}, 'orphans': orph, 'chosen': chosen, 'm': M,
           'built': pd.Timestamp.now().strftime('%Y-%m-%d')}, open('site/data.json', 'w'), default=str)
# explorer table: all still-cut research grants, with cardiology flag
d = pd.read_pickle('data/scored.pkl')
u = raw.drop_duplicates('Award ID').set_index('Award ID')
txt = (u['Grant Title'].fillna('') + ' ' + u['Grant Abstract'].fillna('')).str.lower()
hw = txt.str.count(r'\b(?:heart|cardiac|cardio\w*|cardiomyocyte\w*|myocard\w*|coronary|arrhythm\w*|atrial|ventricul\w*|cardiomyopath\w*)\b')
cardio = (hw >= 3) | u['Spending Categories'].fillna('').str.contains('Cardiovascular|Heart Disease')
rows = [{'id': r['Award ID'], 'code': r['Activity Code'], 'title': r['Grant Title'], 'org': str(r['Grantee Organization']).title(),
         'left': num(r['Funds Remaining Before Disruption']), 'orphan': bool(r.orphaned), 'cardio': bool(cardio.get(r['Award ID'], False)),
         'pmid': None if pd.isna(r.get('n_pmid')) else int(r.n_pmid), 'geo': None if pd.isna(r.get('n_geo')) else int(r.n_geo)} for _, r in d.iterrows()]
open('site/grants.json', 'w').write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in rows) + '\n]')
print([(t['feature'], t['p'], t.get('p_bh')) for t in M['tests'] if 'p_bh' in t]); print(sum(r['cardio'] for r in rows), 'cardio rows in table')
