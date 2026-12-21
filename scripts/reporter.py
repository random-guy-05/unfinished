"""For each disrupted grant: all RePORTER awards under its core number -> is the project still funded?"""

import pandas as pd, json, subprocess, os, time

CACHE = "data/reporter_cache.json"
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
d = pd.read_csv("data/nih-grants-all.csv")
d = d[(d["Current Status"] == "Disrupted") & ~d["Activity Code"].str.match(r"^(T|F|K|R25|R13|D43)")]
fields = [
    "ProjectNum",
    "FiscalYear",
    "AwardAmount",
    "ProjectStartDate",
    "ProjectEndDate",
    "ContactPiName",
    "IsActive",
    "ProjectTitle",
    "Organization",
    "AwardNoticeDate",
]
for n, (a, core) in enumerate(zip(d["Award ID"], d["Activity Code"] + d["Award ID"])):
    if a in cache:
        continue
    body = json.dumps({"criteria": {"project_nums": [core]}, "include_fields": fields, "limit": 500})
    for i in range(4):
        r = subprocess.run(
            [
                "curl",
                "-s",
                "-m",
                "60",
                "-X",
                "POST",
                "https://api.reporter.nih.gov/v2/projects/search",
                "-H",
                "Content-Type: application/json",
                "-d",
                body,
            ],
            capture_output=True,
            text=True,
        )
        try:
            cache[a] = json.loads(r.stdout)["results"]
            break
        except Exception:
            time.sleep(3 * (i + 1))
    time.sleep(1.0)
    if n % 25 == 0:
        json.dump(cache, open(CACHE, "w"))
        print(n, flush=True)
json.dump(cache, open(CACHE, "w"))
print("done", len(cache))
