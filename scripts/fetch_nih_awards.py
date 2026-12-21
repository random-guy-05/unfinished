"""Cache NIH RePORTER records by award ID, one project or a batch at a time."""

import json
import subprocess
import time
from pathlib import Path

import pandas as pd
from grant_cohort import EXCLUDED_ACTIVITIES

CACHE = Path("data/reporter_cache.json")
PAGE_SIZE = 500
FIELDS = [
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


def fetch_page(projects, offset):
    body = json.dumps(
        {
            "criteria": {"project_nums": projects},
            "include_fields": FIELDS,
            "limit": PAGE_SIZE,
            "offset": offset,
        }
    )
    for attempt in range(4):
        try:
            response = subprocess.run(
                [
                    "curl",
                    "-fsS",
                    "-m",
                    "120",
                    "https://api.reporter.nih.gov/v2/projects/search",
                    "-H",
                    "Content-Type: application/json",
                    "-d",
                    body,
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            page = json.loads(response.stdout)
            return page["results"], page["meta"]["total"]
        except (subprocess.CalledProcessError, json.JSONDecodeError, KeyError) as error:
            if attempt == 3:
                raise RuntimeError(f"RePORTER failed at offset {offset}") from error
            time.sleep(3 * (attempt + 1))


def fetch_projects(projects):
    records = []
    while True:
        page, total = fetch_page(projects, len(records))
        records.extend(page)
        if len(records) >= total:
            return records
        if not page:
            raise RuntimeError("Incomplete RePORTER response. Batch left uncached.")
        time.sleep(1)


def update_cache(batch_size=1):
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    grants = pd.read_csv("data/nih-grants-all.csv")
    eligible = grants["Current Status"].eq("Disrupted") & ~grants[
        "Activity Code"
    ].str.match(EXCLUDED_ACTIVITIES, na=True)
    awards = grants.loc[eligible].drop_duplicates("Award ID")
    pending = [
        (award, code + award)
        for award, code in zip(awards["Award ID"], awards["Activity Code"])
        if award not in cache
    ]

    for start in range(0, len(pending), batch_size):
        batch = pending[start : start + batch_size]
        records = fetch_projects([project for _, project in batch])
        for award, project in batch:
            cache[award] = [
                row
                for row in records
                if row.get("core_project_num") == project
                or project in row["project_num"]
            ]
        temporary = CACHE.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(cache))
        temporary.replace(CACHE)
        print(f"{start + len(batch)}/{len(pending)} awards", flush=True)
        time.sleep(1)


if __name__ == "__main__":
    update_cache()
