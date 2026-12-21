"""Count disrupted cardiovascular awards and the public evidence linked to them."""

import json
from pathlib import Path

import pandas as pd
from grant_cohort import EXCLUDED_ACTIVITIES, classify_awards


def percent(part, total):
    return round(100 * part / total, 1) if total else None


def summarize(awards, scored, provenance):
    disrupted = awards["Current Status"].eq("Disrupted")
    cardiac = awards["cardio"]
    research = (
        cardiac
        & disrupted
        & ~awards["Activity Code"].str.match(EXCLUDED_ACTIVITIES, na=True)
    )
    # Keep the NIH export order, even if the scoring table is sorted differently.
    candidates = scored.reindex(awards.index[research])
    orphaned = candidates.loc[candidates["orphaned"].eq(True)]
    records = []
    for award_id, grant in orphaned.iterrows():
        remaining = grant["Funds Remaining Before Disruption"]
        records.append(
            {
                "id": award_id,
                "code": grant["Activity Code"],
                "title": grant["Grant Title"],
                "org": str(grant["Grantee Organization"]).title(),
                "pi": str(grant["pi"]).title(),
                "left": None if pd.isna(remaining) else float(remaining),
                "pmid": None if pd.isna(grant["n_pmid"]) else int(grant["n_pmid"]),
                "geo": None if pd.isna(grant["n_geo"]) else int(grant["n_geo"]),
                "own": int(provenance.get(award_id, {}).get("own", 0)),
            }
        )
    with_geo = [row for row in records if (row["geo"] or 0) > 0]
    return {
        "all_nih": len(awards),
        "all_still_cut_pct": percent(int(disrupted.sum()), len(awards)),
        "cardio_all": int(cardiac.sum()),
        "cardio_still_cut": int((cardiac & disrupted).sum()),
        "cardio_still_cut_pct": percent(
            int((cardiac & disrupted).sum()), int(cardiac.sum())
        ),
        "cardio_research_still_cut": int(research.sum()),
        "cardio_orphaned": len(records),
        "cardio_orphaned_papers": sum((row["pmid"] or 0) > 0 for row in records),
        "cardio_orphaned_geo": len(with_geo),
        "cardio_orphaned_own": sum(row["own"] > 0 for row in with_geo),
        "orphans": records,
    }


if __name__ == "__main__":
    scored = pd.read_pickle("data/scored.pkl").set_index("Award ID")
    provenance = json.loads(Path("data/provenance.json").read_text())
    report = summarize(classify_awards(), scored, provenance)
    output = Path("data/analysis/cardio_funnel.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=1, allow_nan=False))
    print(f"{report['cardio_still_cut']} disrupted cardiac grants. Wrote {output}.")
