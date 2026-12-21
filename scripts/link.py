"""Link disrupted NIH grants -> PubMed papers -> GEO / SRA datasets (NCBI E-utilities)."""

import pandas as pd, json, time, urllib.parse, os, subprocess

E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
CACHE = "data/link_cache.json"
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def get(path, **p):
    p.update(tool="unfinished-hackathon", retmode="json")
    url = E + path + "?" + urllib.parse.urlencode(p, doseq=True)
    for i in range(5):
        time.sleep(0.36)
        r = subprocess.run(["curl", "-s", "-m", "60", url], capture_output=True, text=True)
        try:
            j = json.loads(r.stdout)
            if "error" in j and "esearchresult" not in j and "linksets" not in j:
                raise ValueError(j["error"])
            if "esearchresult" in j and "idlist" not in j["esearchresult"]:
                raise ValueError("bad")
            return j
        except Exception:
            time.sleep(3 * (i + 1))
    raise RuntimeError("failed " + url)


d = pd.read_csv("data/nih-grants-all.csv")
d = d[(d["Current Status"] == "Disrupted") & ~d["Activity Code"].str.match(r"^(T|F|K|R25|R13|D43)")]
txt = (d["Grant Title"].fillna("") + " " + d["Grant Abstract"].fillna("")).str.lower()
pri = txt.str.contains(
    r"\b(?:heart|cardiac|cardiomyocyte|myocard\w*|embryo\w*|organogenesis|morphogenesis|congenital|birth defect\w*|fetal|organoid\w*|gastrulation|neural crest)\b"
).astype(int) * 2 + txt.str.contains(
    r"single[- ]cell|scrna|snrna|rna[- ]seq|transcriptom|atac|sequencing"
).astype(int)
sc = pd.read_pickle("data/scored.pkl").set_index("Award ID")["orphaned"]
pri = pri + d["Award ID"].map(sc).fillna(False).astype(int) * 10
ids = list(dict.fromkeys(d.assign(pri=pri).sort_values("pri", ascending=False)["Award ID"]))
for n, a in enumerate(ids):
    if a in cache:
        continue
    pm = get("esearch.fcgi", db="pubmed", term=f"{a}[gr]", retmax=500)["esearchresult"]["idlist"]
    geo = []
    sra = []
    if pm:
        for db, ln in (("gds", "pubmed_gds"), ("sra", "pubmed_sra")):
            r = get("elink.fcgi", dbfrom="pubmed", db=db, id=",".join(pm[:200]), linkname=ln)
            out = [
                l
                for ls in r.get("linksets", [])
                for dbl in ls.get("linksetdbs", [])
                for l in dbl.get("links", [])
            ]
            (geo if db == "gds" else sra).extend(out)
    # direct GEO text match on grant number (some series cite grants)
    g2 = get("esearch.fcgi", db="gds", term=f"{a} AND gse[ETYP]", retmax=100)["esearchresult"]["idlist"]
    cache[a] = {"pmids": pm, "gds": sorted(set(geo)), "sra": sorted(set(sra)), "gds_text": g2}
    if n % 10 == 0:
        json.dump(cache, open(CACHE, "w"))
        print(n, len(ids), flush=True)
json.dump(cache, open(CACHE, "w"))
print("done", len(cache))
