"""Find PubMed publications and GEO or SRA records for disrupted NIH awards."""

import json
import subprocess
import time
import urllib.parse
from pathlib import Path

import pandas as pd
from grant_cohort import EXCLUDED_ACTIVITIES

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
CACHE = Path("data/link_cache.json")
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}


def get(path, **params):
    params.update(tool="unfinished-hackathon", retmode="json")
    url = EUTILS + path + "?" + urllib.parse.urlencode(params, doseq=True)
    for attempt in range(5):
        time.sleep(0.36)
        try:
            response = subprocess.run(
                ["curl", "-fsS", "-m", "60", url],
                check=True,
                capture_output=True,
                text=True,
            )
            result = json.loads(response.stdout)
            if path == "esearch.fcgi":
                if not isinstance(result.get("esearchresult", {}).get("idlist"), list):
                    raise ValueError("Missing search IDs")
            elif not isinstance(result.get("linksets"), list):
                raise ValueError("Missing link sets")
            return result
        except (subprocess.CalledProcessError, ValueError) as error:
            if attempt == 4:
                raise RuntimeError(f"NCBI request failed for {path}") from error
            time.sleep(3 * (attempt + 1))


d = pd.read_csv("data/nih-grants-all.csv")
d = d[
    (d["Current Status"] == "Disrupted")
    & ~d["Activity Code"].str.match(EXCLUDED_ACTIVITIES)
]
txt = (d["Grant Title"].fillna("") + " " + d["Grant Abstract"].fillna("")).str.lower()
pri = txt.str.contains(
    r"\b(?:heart|cardiac|cardiomyocyte|myocard\w*|embryo\w*|organogenesis|morphogenesis|congenital|birth defect\w*|fetal|organoid\w*|gastrulation|neural crest)\b"
).astype(int) * 2 + txt.str.contains(
    r"single[- ]cell|scrna|snrna|rna[- ]seq|transcriptom|atac|sequencing"
).astype(int)
# A previous scoring pass can prioritize requests, but a fresh run has no scores.
if Path("data/scored.pkl").exists():
    previous = pd.read_pickle("data/scored.pkl").set_index("Award ID")["orphaned"]
    pri += 10 * d["Award ID"].map(previous).eq(True).astype(int)
ids = list(
    dict.fromkeys(d.assign(pri=pri).sort_values("pri", ascending=False)["Award ID"])
)
for n, a in enumerate(ids):
    if a in cache:
        continue
    pm = get("esearch.fcgi", db="pubmed", term=f"{a}[gr]", retmax=500)["esearchresult"][
        "idlist"
    ]
    geo = []
    sra = []
    if pm:
        for db, ln in (("gds", "pubmed_gds"), ("sra", "pubmed_sra")):
            r = get(
                "elink.fcgi", dbfrom="pubmed", db=db, id=",".join(pm[:200]), linkname=ln
            )
            out = [
                l
                for ls in r.get("linksets", [])
                for dbl in ls.get("linksetdbs", [])
                for l in dbl.get("links", [])
            ]
            (geo if db == "gds" else sra).extend(out)
    # direct GEO text match on grant number (some series cite grants)
    g2 = get("esearch.fcgi", db="gds", term=f"{a} AND gse[ETYP]", retmax=100)[
        "esearchresult"
    ]["idlist"]
    cache[a] = {
        "pmids": pm,
        "gds": sorted(set(geo)),
        "sra": sorted(set(sra)),
        "gds_text": g2,
    }
    if n % 10 == 0:
        CACHE.write_text(json.dumps(cache))
        print(n, len(ids), flush=True)
CACHE.write_text(json.dumps(cache))
print("done", len(cache))
