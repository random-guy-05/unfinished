"""For each orphaned grant with GEO links: is the data the PI's own (PI surname among GEO contributors) and is any of it single-cell?"""

import pandas as pd, json, subprocess, time, urllib.parse, re, os

d = pd.read_pickle("data/scored.pkl")
L = json.load(open("data/link_cache.json"))
CACHE = "data/geo_meta_cache.json"
C = json.load(open(CACHE)) if os.path.exists(CACHE) else {}


def curl(u):
    time.sleep(0.35)
    return subprocess.run(["curl", "-s", "-m", "60", u], capture_output=True, text=True).stdout


c = d[(d.orphaned == True) & (d.n_geo > 0)]
out = {}
for _, r in c.iterrows():
    a = r["Award ID"]
    uids = sorted(set(L[a]["gds"]) | set(L[a]["gds_text"]))
    js = json.loads(
        curl(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?"
            + urllib.parse.urlencode(
                {
                    "db": "gds",
                    "id": ",".join(uids[:200]),
                    "retmode": "json",
                    "tool": "unfinished-hackathon",
                }
            )
        )
    )["result"]
    gses = [js[u] for u in js.get("uids", []) if js[u].get("entrytype") == "GSE"]
    sur = str(r["pi"]).split(",")[0].strip().lower() if isinstance(r["pi"], str) else ""
    own = 0
    sc = 0
    rows = []
    for x in gses:
        acc = x["accession"]
        if acc not in C:
            t = curl(
                f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={acc}&targ=self&form=text&view=brief"
            )
            C[acc] = {
                "contrib": [
                    l.split("=", 1)[1].strip()
                    for l in t.splitlines()
                    if l.startswith("!Series_contributor")
                ]
            }
        contrib = " ".join(C[acc]["contrib"]).lower().replace(",", " ")
        isown = bool(sur) and any(w in contrib.split() for w in re.split(r"[\s-]+", sur) if len(w) > 2)
        issc = bool(
            re.search(
                r"single[- ]?cell|scrna|snrna|10x|single nucle|multiome|spatial",
                (x["title"] + " " + x.get("summary", "")).lower(),
            )
        )
        own += isown
        sc += isown and issc
        rows.append([acc, isown, issc, x["n_samples"], x["title"][:90]])
    out[a] = {"pi": r["pi"], "gse": len(gses), "own": own, "own_sc": sc, "rows": rows}
    json.dump(C, open(CACHE, "w"))
    print(
        a,
        r["Activity Code"],
        str(r["pi"])[:25],
        "| GSE",
        len(gses),
        "own",
        own,
        "own single-cell",
        sc,
        "|",
        r["Grant Title"][:70],
        flush=True,
    )
json.dump(out, open("data/provenance.json", "w"), indent=1)
