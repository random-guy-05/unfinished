"""Assemble the atrial fibrillation site from the published analysis snapshot."""

import argparse
import json
from datetime import date
from pathlib import Path

import pandas as pd
from build_directory import directory_items

W = Path(__file__).resolve().parents[1]
# Date of the published analysis, independent of directory updates and rebuilds.
SNAPSHOT = date(2026, 12, 12)


def read_json(path):
    return json.loads((W / path).read_text(encoding="utf-8"))


def build(snapshot_date):
    stats = read_json("data/analysis/cardio_funnel.json")
    cf = {k: v for k, v in stats.items() if k != "orphans"}
    F = [
        {
            "n": cf["all_nih"],
            "label": "NIH grants frozen or terminated since early 2025 (Grant Witness)",
        },
        {
            "n": cf["cardio_all"],
            "label": "are about the heart: cardiac terms throughout the abstract, or a cardiovascular spending category",
        },
        {
            "n": cf["cardio_still_cut"],
            "label": f"are still cut today; the other {100 - cf['cardio_still_cut_pct']:.0f}% were reinstated or unfrozen",
        },
    ]
    F += [
        {
            "n": 3,
            "label": "have an aim that public data can test today (we read all 43 abstracts)",
        },
        {
            "n": 1,
            "label": "continued here: a UC Davis fellowship on what starts atrial fibrillation",
        },
    ]
    c = (
        pd.read_csv(f"{W}/data/cardio_disrupted_all.csv")
        .drop_duplicates("Award ID")
        .set_index("Award ID")
    )
    r = c.loc["HL168956"]
    chosen = {
        "id": "HL168956",
        "code": "F31",
        "title": "Mechanisms Underpinning Afterload-Induced Atrial Fibrillation",
        "pi": "Daphne A. Diloretto (predoctoral fellow)",
        "org": "University of California, Davis",
        "mechanism": "F31 predoctoral fellowship to promote diversity (NHLBI)",
        "start": r["Project Start Date"],
        "end_planned": r["Project End Date (Original)"],
        "disrupted": r["Earliest Disruption"],
        "obligated": float(r["Funds Obligated Before Disruption"]),
        "spent": float(r["Funds Spent Before Disruption"]),
        "left": float(r["Funds Remaining Before Disruption"]),
        "reporter": r["RePORTER"],
        "papers": 6,
    }
    A = {}
    for n in ["ellinor", "carebank", "periheart", "hulsmans"]:
        A[n] = read_json(f"data/analysis/af_{n}.json")
    lab = {
        "ellinor": "Left atria, AF vs none (Ellinor lab, 2024)",
        "carebank": "Right atria, CAREBANK cohort",
        "periheart": "Right atria, PERIHEART cohort",
        "hulsmans": "Left atria, whole cells (Hulsmans 2023)",
    }
    share = {n: A[n]["share"]["NLRP3"] for n in A}
    share_il1b = {n: A[n]["share"]["IL1B"] for n in A}
    amb = {n: A[n]["ambient_by_ct"] for n in ["ellinor", "carebank", "periheart"]}
    xs = []
    for n in ["ellinor", "carebank", "periheart"]:
        for d in A[n]["donor_table"]:
            row = {"a": n}
            for g in ["NLRP3", "IL1B", "PYCARD", "CASP1", "GSDMD", "IL18"]:
                if f"xs|{g}" in d:
                    row[g] = d[f"xs|{g}"]
            if len(row) > 1:
                xs.append(row)
    el = [
        {
            "grp": d["grp"],
            "mac": d.get("NLRP3|Macrophage"),
            "cm": d.get("NLRP3|Cardiomyocyte"),
            "fb": d.get("NLRP3|Fibroblast"),
        }
        for d in A["ellinor"]["donor_table"]
    ]
    SP = read_json("data/analysis/spatial_nlrp3.json")
    secs = [x for x in SP["sections"] if x.get("NLRP3")]
    D = {
        "funnel": F,
        "cf": cf,
        "orphans": directory_items(),
        "chosen": chosen,
        "af": {
            "labels": lab,
            "n": {
                k: {
                    "units": v["nuclei"],
                    "donors": v["donors"],
                    "kind": list(v["suspension"])[0],
                    "groups": v["groups"],
                }
                for k, v in A.items()
            },
            "share": share,
            "share_il1b": share_il1b,
            "amb": amb,
            "xs": xs,
            "ellinor_donors": el,
            "tests": A["ellinor"]["af_tests"],
            "tests_hulsmans": A["hulsmans"]["af_tests"],
            "comp": {
                "ellinor": A["ellinor"]["composition"],
                "hulsmans": A["hulsmans"]["composition"],
            },
            "loc": {n: A[n]["loc"]["NLRP3"] for n in A},
            "cell_share": {n: A[n]["cell_share"] for n in A},
            "spatial": {
                "sections": [
                    {
                        "name": x["name"],
                        "set": x["set"],
                        "spots": x["spots"],
                        "umis": x["NLRP3"]["umis"],
                        "rr": {
                            k: x["NLRP3"][k]
                            for k in ["Macrophage", "Heart muscle", "Fibrosis"]
                        },
                        "il1b": (
                            {
                                k: x["IL1B"][k]
                                for k in ["Macrophage", "Heart muscle", "Fibrosis"]
                            }
                            if x.get("IL1B")
                            else None
                        ),
                        "mac": x["nlrp3_mac_rich"],
                        "mus": x["nlrp3_muscle_rich"],
                        "c2l": x.get("c2l"),
                    }
                    for x in secs
                ],
                "n_all": len(SP["sections"]),
                "n_healthy_all": sum(
                    1 for x in SP["sections"] if x["set"].startswith("Healthy")
                ),
                "maps": SP["maps"],
            },
            "total_units": sum(v["nuclei"] for v in A.values()),
            "total_donors": sum(v["donors"] for v in A.values()),
        },
        "built": snapshot_date,
    }

    return D


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    parser.add_argument("--snapshot-date", type=date.fromisoformat, default=SNAPSHOT)
    parser.add_argument("--output-dir", type=Path, default=W / "site")
    args = parser.parse_args()
    data = build(args.snapshot_date.isoformat())
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False).encode()
    target = args.output_dir / "data.json"
    if args.check:
        if not target.is_file() or target.read_bytes() != payload:
            raise SystemExit(
                f"{target} is missing or differs from the analysis snapshot"
            )
        print(f"Verified {target}")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        print(f"Wrote {target}")


if __name__ == "__main__":
    main()
