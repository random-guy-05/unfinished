"""esummary for GEO uids linked to given grants -> data/geo_<award>.json"""
import json, subprocess, sys, time, urllib.parse
L=json.load(open('data/link_cache.json'))
def es(ids):
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?'+urllib.parse.urlencode({'db':'gds','id':','.join(ids),'retmode':'json','tool':'unfinished-hackathon'})
    time.sleep(0.4); return json.loads(subprocess.run(['curl','-s','-m','60',url],capture_output=True,text=True).stdout)['result']
out={}
for a in sys.argv[1:]:
    ids=sorted(set(L[a]['gds'])|set(L[a]['gds_text']))
    rows=[]
    for i in range(0,len(ids),100):
        r=es(ids[i:i+100])
        for u in r.get('uids',[]):
            x=r[u]; rows.append({k:x.get(k) for k in ['accession','title','gdstype','n_samples','taxon','pdat','summary','entrytype','ftplink']})
    out[a]=rows
    print(a,len(rows))
    for x in rows:
        if x['entrytype']=='GSE': print('  ',x['accession'],x['n_samples'],x['taxon'],'|',x['gdstype'],'|',x['title'][:110])
json.dump(out,open('data/geo_summary.json','w') if len(sys.argv)>2 else open(f'data/geo_{sys.argv[1]}.json','w'),indent=1)
