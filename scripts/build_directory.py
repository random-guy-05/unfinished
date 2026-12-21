"""Directory of every still-cut cardiovascular grant on Grant Witness (NIH, AHRQ, CDC, NSF), each read by hand.

1. Broad keyword pass over title + abstract (+ NIH spending categories) of every grant that is not restored.
2. Each hit was read and kept only if it is about the heart, blood vessels, blood pressure, stroke or thrombosis
   (or trains people for that field). Kept grants carry a topic and a verdict: can public data finish part of it today?
3. NIH RePORTER check: is any award under the same core project number still active?

Outputs: site/data.json, data/directory/directory.json and data/directory/directory.csv
"""
import os, re, json, time, subprocess
import pandas as pd

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = f'{W}/data/directory/reporter.json'

CORE = (r'heart|cardiac|cardio\w*|cardiomyocyte\w*|myocard\w*|coronary|arrhythm\w*|atrial|ventricul\w*|cardiomyopath\w*|aort\w*|'
        r'atheroscler\w*|hypertensi\w*|blood pressure|vascular|endotheli\w*|stroke|thromb\w*|cholesterol|lipoprotein|dyslipid\w*|valv\w*|'
        r'congenital heart|fontan|hlhs|preeclampsia|cardiometabolic|angiogen\w*|arter\w*|aneurysm|embolism|venous|vasculitis|kawasaki|'
        r'syncope|tachycardi\w*|fibrillation|ischemi\w*|infarct\w*|hemodynamic\w*')
RX = re.compile(r'\b(?:' + CORE + r')\b')

# Hand review of every keyword hit. Not listed = read and judged not cardiovascular (e.g. glaucoma, kidney, pancreatic cancer).
# verdict: Yes = a public-data aim, done here; Partly = some aims testable with named public data; No = needs the team, a cohort, a trial or a lab.
CARDIAC_REVIEWS = {
 'HL168956': ('Arrhythmia', 'Yes', 'Done here. Its premise (NLRP3 inside atrial heart muscle) tested in 147 public human atria: macrophages make it; heart-muscle signal is leakage.'),
 'CA260513': ('Heart & COVID-19', 'Yes', 'Done here. COVID heart endothelium in 27 public autopsy hearts; the signal traced to tissue handling, not COVID.'),
 'HL176055': ('Vascular aging', 'Partly', 'Estrogen receptor alpha (ESR1) in aortic smooth muscle by sex and age, from public human aorta single-cell atlases; stiffness physiology needs the lab.'),
 'HL159038': ('Pulmonary hypertension', 'Partly', 'SIN3A and BMPR2 expression in public PAH vs control lung transcriptomes (GEO); the epigenetic mechanism needs the lab.'),
 'HL164874': ('Pulmonary hypertension', 'Partly', 'Mitochondrial stress-response (UPRmt) genes in PAH endothelial and smooth-muscle cells from public lung atlases; the causal tests need the lab.'),
 'HL171586': ('Heart muscle biology', 'Partly', 'PDE1A/PDE1C expression by cell type and in failing vs healthy human hearts from public atlases; calcium handling needs the lab.'),
 'HL163871': ('Atherosclerosis', 'Partly', 'PERK (EIF2AK3) and its targets in public human plaque transcriptomes and single-cell atlases; TMAO feeding experiments need the lab.'),
 'DK139021': ('Hypertension', 'Partly', 'Olfr558 / OR51E2 expression by sex and kidney cell type in public kidney atlases; blood-pressure physiology needs the lab.'),
 'CA261898': ('Cardio-oncology', 'Partly', 'Public stem-cell heart-muscle doxorubicin datasets and published risk variants; the children’s genotypes are controlled.'),
 'HL159032': ('Preeclampsia', 'Partly', 'Platelet and coagulation genes in public preeclamptic vs normal placenta transcriptomes; platelet function needs the lab.'),
 'HG013773': ('Coronary disease', 'Partly', 'Clopidogrel-resistance allele frequencies in public genomes; patient genotypes are controlled.'),
 'AG075327': ('Cardiovascular disparities', 'Partly', 'A biological-age proxy from public NHANES; the study cohorts are controlled-access.'),
 'MD019298': ('Congenital heart disease', 'Partly', 'Drive time to adult congenital heart centers in Texas from public census and provider data; surveys and the care model need the team.'),
 'HL172608': ('Cardiovascular epidemiology', 'Partly', 'County CVD deaths (CDC WONDER) against public outage records (EAGLE-I); daily hospital data in New York are restricted.'),
 'AG075210': ('Heart failure', 'Partly', 'Hospital-level heart-failure readmissions are public (CMS Care Compare); the life-course cohort analysis needs restricted data.'),
 'HS029026': ('Cardiac surgery', 'Partly', 'Hospital-level cardiac-surgery outcomes are public (CMS Care Compare); patient-level infection data are not.'),
 'HS029017': ('Chest pain', 'Partly', 'National ED chest-pain visit patterns from public NHAMCS; the rapid-evaluation trial needs the team.'),
 'AI130110': ('Heart & infection', 'No', 'Cardiac damage in influenza needs infection models in the lab.'),
 'DK138390': ('Vascular access', 'No', 'Arteriovenous fistula failure needs patient samples and animal models.'),
 'HL169359': ('Thrombosis', 'No', 'Platelet–fibrin binding is protein biophysics in the lab.'),
 'HL172648': ('Cardiometabolic', 'No', 'Hormone-therapy cardiovascular effects need the study’s own participants or models.'),
 'HL177518': ('Cardiometabolic', 'No', 'New prospective cohort.'),
 'HD107609': ('Cardiometabolic', 'No', 'New prospective cohort.'),
 'HL144928': ('Diagnostics', 'No', 'Smartphone biomarker device; needs the hardware.'),
 'MD019279': ('Cardiovascular prevention', 'No', 'Community intervention.'),
 'MD014722': ('Cardiovascular disparities', 'No', 'Behavioural trial.'),
 'HL164760': ('Cardiovascular risk', 'No', 'Interviews and controlled cohorts.'),
 'HL159046': ('Cardiovascular prevention', 'No', 'Peer-coach intervention.'),
 'MD017348': ('Cardiometabolic', 'No', 'Multi-level community center.'),
 'MD017961': ('Hypertension', 'No', 'Clinic intervention.'),
 'MD016465': ('Stroke', 'No', 'Video intervention trial for blood pressure after stroke.'),
 'MD018916': ('Hypertension in pregnancy', 'No', 'New survey of the study population.'),
 'AG074213': ('Cardiovascular risk & brain', 'No', 'Brain imaging in the study cohort.'),
 'AG072681': ('Vascular risk & dementia', 'No', 'Pooled cohorts are controlled-access.'),
 'AG090048': ('Cardiometabolic', 'No', 'UK Biobank analysis needs an approved application.'),
 'DC021065': ('Stroke', 'No', 'Restricted claims data.'),
 'HD094731': ('Stroke', 'No', 'Rehabilitation trial.'),
 'AG088478': ('Stroke', 'No', 'Brain-stimulation trial.'),
 'AG090102': ('Stroke', 'No', 'Cohort follow-up.'),
 'HS029513': ('Stroke', 'No', 'Clinical decision-support evaluation.'),
 'HS030221': ('Thrombosis', 'No', 'Health-system records.'),
 'HS029817': ('Hypertension', 'No', 'Implementation study in clinics.'),
 'HS028926': ('Cardiovascular prevention', 'No', 'Implementation study in primary care.'),
 'HL105400': ('Training', 'No', 'Training program.'),
 'HL168795': ('Training', 'No', 'Training program.'),
 'HL126145': ('Training', 'No', 'Training program.'),
 'HL172263': ('Training', 'No', 'Training program.'),
 'HL177880': ('Conference', 'No', 'Conference grant.'),
 'HL155845': ('Lung vasculature', 'Partly', 'Lung endothelial heterogeneity in public lung atlases, including the PI’s own deposited data (GSE266988); the disease models need the lab.'),
}


def reporter(code, aid):
    """All RePORTER projects under the core number; None if the lookup failed."""
    if not code:
        return []
    body = json.dumps({"criteria": {"project_nums": [code + aid]},
                       "include_fields": ["ProjectNum", "FiscalYear", "IsActive", "ProjectEndDate"], "limit": 100})
    for i in range(4):
        r = subprocess.run(['curl', '-s', '-m', '60', '-X', 'POST', 'https://api.reporter.nih.gov/v2/projects/search',
                            '-H', 'Content-Type: application/json', '-d', body], capture_output=True, text=True)
        try:
            return json.loads(r.stdout)['results']
        except Exception:
            time.sleep(3 * (i + 1))
    return None


def main():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from screen_agency_grants import load
    from noncardiac_reviews import NONCARDIAC_REVIEWS
    allg = load()                                   # every still-cut grant, all four agencies
    allg = allg.set_index('id')
    # cardiovascular keyword pass (reported in the funnel)
    t = (allg.title + ' ' + allg.abstract).str.lower()
    cv_hits = int(((t.apply(lambda x: len(RX.findall(x))) >= 3) | allg.title.str.lower().apply(lambda x: bool(RX.search(x)))).sum())
    shortlist = pd.read_csv(f'{W}/data/directory/hand_reviewed_shortlist.csv', dtype=str)['id'].tolist()
    verdicts = {}
    for k, v in CARDIAC_REVIEWS.items():  verdicts[k] = (True,) + v
    for k, v in NONCARDIAC_REVIEWS.items(): verdicts[k] = (False,) + v
    for k in shortlist:
        verdicts.setdefault(k, (False, '', 'No', 'Read by hand: needs new samples, lab work, a trial or restricted data.'))
    # every other still-cut grant, read by hand title by title (data/directory/verdicts_rest.json)
    for k, (verdict, topic, why, _code) in json.load(open(f'{W}/data/directory/verdicts_rest.json')).items():
        verdicts.setdefault(k, (False, topic, verdict, why))
    missing = set(allg.index) - set(verdicts)
    assert not missing, f'{len(missing)} still-cut grants have no verdict'
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    out = []
    for aid, (cv, topic, verdict, why) in verdicts.items():
        r = allg.loc[aid]
        if isinstance(r, pd.DataFrame): r = r.iloc[0]
        code = r['code']
        check = r['agency'] in ('NIH', 'AHRQ') and (cv or verdict != 'No')
        if check and aid not in cache:
            cache[aid] = reporter(code, aid); time.sleep(0.6)
        res = cache.get(aid) or []
        active = [x['project_num'] for x in res if x.get('is_active') and not str(x['project_num']).startswith('3')] if check else []
        out.append({'id': aid, 'agency': r['agency'], 'code': code, 'title': r['title'],
                    'org': str(r['org']).title().replace(' Of ', ' of ').replace(' At ', ' at ').replace(' And ', ' and '),
                    'state': r['state'] if isinstance(r['state'], str) else '', 'field': r['field'], 'status': r['status'], 'disrupted': r['disrupted'],
                    'left': float(r['left']) if pd.notna(r['left']) else None, 'cardio': cv, 'topic': topic or (r['field'] if isinstance(r['field'], str) and r['field'] else r['agency']),
                    'verdict': verdict, 'why': why, 'checked': bool(check), 'active_awards': active, 'link': r['link']})
    json.dump(cache, open(CACHE, 'w'))
    order = {'Yes': 0, 'Partly': 1, 'No': 2}
    out.sort(key=lambda o: (order[o['verdict']], not o['cardio'], -(o['left'] or 0)))
    meets = [o for o in out if o['verdict'] != 'No']
    cvd = [o for o in out if o['cardio']]
    meta = {'built': pd.Timestamp.now().strftime('%Y-%m-%d'), 'still_cut': int(len(allg)), 'read_by_hand': len(out),
            'cv_keyword_hits': cv_hits, 'cv_kept': len(cvd), 'cv_meets': sum(1 for o in cvd if o['verdict'] != 'No'),
            'meets': len(meets), 'yes': sum(1 for o in out if o['verdict'] == 'Yes'), 'partly': sum(1 for o in out if o['verdict'] == 'Partly'),
            'meets_by_agency': pd.Series([o['agency'] for o in meets]).value_counts().to_dict(),
            'parent_active': sum(1 for o in meets if o['active_awards']), 'meets_unspent': round(sum(o['left'] or 0 for o in meets))}
    json.dump({'meta': meta, 'grants': out}, open(f'{W}/data/directory/directory.json', 'w'), separators=(',', ':'))
    pd.DataFrame(out).to_csv(f'{W}/data/directory/directory.csv', index=False)
    print(meta)


def directory_items():
    """Read the saved four-agency reviews in the format used by the website."""
    d = json.load(open(f'{W}/data/directory/directory.json'))
    return [{'id': x['id'], 'code': x['code'], 'title': x['title'], 'org': x['org'] + (', ' + x['state'] if x['state'] else ''),
                     'left': x['left'], 'can': x['verdict'], 'why': x['why']} for x in d['grants']]


def update_page():
    D = json.load(open(f'{W}/site/data.json'))
    D['orphans'] = directory_items()
    json.dump(D, open(f'{W}/site/data.json', 'w'), separators=(',', ':'))
    print('directory items:', len(D['orphans']))


if __name__ == '__main__':
    main()
    update_page()
