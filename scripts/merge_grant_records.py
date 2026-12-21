"""Join disrupted awards to RePORTER funding records and publication links."""

import json
from pathlib import Path

import pandas as pd
from grant_cohort import EXCLUDED_ACTIVITIES

grants = pd.read_csv("data/nih-grants-all.csv")
grants = (
    grants[
        (grants["Current Status"] == "Disrupted")
        & ~grants["Activity Code"].str.match(EXCLUDED_ACTIVITIES)
    ]
    .drop_duplicates("Award ID")
    .copy()
)
publication_links = json.loads(Path("data/link_cache.json").read_text())
awards = json.loads(Path("data/reporter_cache.json").read_text())
description = (
    grants["Grant Title"].fillna("") + " " + grants["Grant Abstract"].fillna("")
).str.lower()
grants["cardiac"] = description.str.contains(
    r"\b(?:heart|cardiac|cardiomyocyte|myocard\w*|congenital heart)\b"
)
grants["dev"] = description.str.contains(
    r"\b(?:embryo\w*|organogenesis|morphogenesis|congenital|birth defect\w*|fetal|organoid\w*|gastrulation|neural crest)\b"
)
grants["omics_aim"] = description.str.contains(
    r"single[- ]cell|scrna|snrna|rna[- ]seq|transcriptom|atac|spatial"
)
grants["supplement_only"] = grants["Most Recent Full Award Number"].str.startswith("3")


def funding_summary(award_id):
    records = awards.get(award_id)
    if records is None:
        return pd.Series(
            {
                "reporter": False,
                "parent_last_fy": None,
                "parent_active": None,
                "pi": None,
            }
        )
    parent_awards = [
        record for record in records if not str(record["project_num"]).startswith("3")
    ]
    last_year = max([record["fiscal_year"] for record in parent_awards], default=None)
    active = any(record.get("is_active") for record in parent_awards)
    pi = (records[0].get("contact_pi_name") or "").strip() if records else ""
    return pd.Series(
        {
            "reporter": True,
            "parent_last_fy": last_year,
            "parent_active": active,
            "pi": pi,
        }
    )


grants = grants.join(grants["Award ID"].apply(funding_summary))


def publication_summary(award_id):
    entry = publication_links.get(award_id)
    if entry is None:
        return pd.Series(
            {"linked": False, "n_pmid": None, "n_geo": None, "n_sra": None}
        )
    return pd.Series(
        {
            "linked": True,
            "n_pmid": len(entry["pmids"]),
            "n_geo": len(set(entry["gds"]) | set(entry["gds_text"])),
            "n_sra": len(entry["sra"]),
        }
    )


grants = grants.join(grants["Award ID"].apply(publication_summary))
grants["orphaned"] = grants["parent_active"].eq(False)
grants.to_pickle("data/scored.pkl")
linked_grants = grants[grants.linked]
print(
    "linked",
    len(linked_grants),
    "| with GEO",
    (linked_grants.n_geo > 0).sum(),
    "| reporter checked",
    grants.reporter.sum(),
    "| orphaned",
    grants.orphaned.sum(),
    "| parent still active",
    grants.parent_active.sum(),
)
