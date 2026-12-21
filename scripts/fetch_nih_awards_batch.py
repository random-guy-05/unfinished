import json
import re
import subprocess
import time
from pathlib import Path

import pandas as pd

CACHE = Path("data/reporter_cache.json")
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
d = pd.read_csv("data/nih-grants-all.csv")
d = d[
    (d["Current Status"] == "Disrupted")
    & ~d["Activity Code"].str.match(r"^(T|F|K|R25|R13|D43)")
].drop_duplicates("Award ID")
todo = [(a, c + a) for a, c in zip(d["Award ID"], d["Activity Code"]) if a not in cache]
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
    "CoreProjectNum",
]
for i in range(0, len(todo), 40):
    chunk = todo[i : i + 40]
    res = []
    off = 0
    while True:
        body = json.dumps(
            {
                "criteria": {"project_nums": [c for _, c in chunk]},
                "include_fields": fields,
                "limit": 500,
                "offset": off,
            }
        )
        r = json.loads(
            subprocess.run(
                [
                    "curl",
                    "-s",
                    "-m",
                    "120",
                    "-X",
                    "POST",
                    "https://api.reporter.nih.gov/v2/projects/search",
                    "-H",
                    "Content-Type: application/json",
                    "-d",
                    body,
                ],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
        )
        res += r["results"]
        off += 500
        if off >= r["meta"]["total"]:
            break
        time.sleep(1)
    for a, c in chunk:
        cache[a] = [
            x
            for x in res
            if (x.get("core_project_num") or "") == c or re.search(c, x["project_num"])
        ]
    CACHE.write_text(json.dumps(cache))
    print(i + len(chunk), len(todo), len(res), flush=True)
    time.sleep(1)
