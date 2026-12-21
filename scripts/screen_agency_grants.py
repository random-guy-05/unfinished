"""Screen every still-cut grant (NIH, NSF, CDC, AHRQ on Grant Witness) for aims that public data could answer.
Writes data/directory/screen.csv: one row per grant with keyword signal counts and a screening score."""

import os, pandas as pd

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OMICS = r"single[- ]cell|scrna|snrna|rna[- ]?seq|transcriptom\w*|atac[- ]seq|proteom\w*|metabolom\w*|gwas|genome[- ]wide|whole[- ]genome|exome|methylation|epigenom\w*|microbiome|metagenom\w*|polygenic"
PUB = (
    r"nhanes|\bnhis\b|brfss|\bmeps\b|\bpsid\b|health and retirement study|nlsy|american community survey|census data|cdc wonder|\bseer\b|\btcga\b|gtex|"
    r"gene expression omnibus|dbgap|clinicaltrials\.gov|pubmed|\bmimic\b|\bnsduh\b|\byrbs\b|demographic and health survey|landsat|satellite|remote sensing|"
    r"\bnoaa\b|\bhcup\b|national inpatient sample|vital statistics|death certificate|natality|\bnvss\b|add health|\bnhats\b|\bmesa\b|framingham|\baric\b|"
    r"biolincc|all of us|uk biobank|\babcd study|\bfars\b|uniform crime|ipums|public[- ]use|publicly available|public data|open data|existing data|"
    r"secondary analys\w*|secondary data|administrative data|claims data|social media|twitter|reddit"
)
COMP = r"machine learning|deep learning|computational model\w*|simulation|natural language processing|large language model|bioinformatic\w*|meta-analys\w*|systematic review"
NEG = r"\brecruit\w*|randomi[sz]ed|clinical trial|participants will|\bmice\b|\bmouse\b|murine|zebrafish|\brats?\b|intervention|interviews|focus groups|curriculum|workshop|mentoring|undergraduate|k-12|students|teachers"
TRAIN_CODE = r"^(T|R25|R13|D43|R38|U13|R90|K12|KL2|TL1|UE5)"
TRAIN_TXT = r"training program|fellowship program|summer (?:institute|program)|scholars program|conference|symposium|workshop|curricul|broadening participation|\bREU\b|noyce|graduate research fellowship"


def load():
    rows = []
    for ag, ab, fld in [
        ("nih", "Grant Abstract", "Institute"),
        ("nsf", "Grant Abstract", "Directorate"),
        ("cdc", "Grant Description", "Division"),
        ("ahrq", "Grant Abstract", "Institute"),
    ]:
        d = pd.read_csv(f"{W}/data/{ag}-grants-all.csv", low_memory=False).drop_duplicates("Award ID")
        d = d[d["Current Status"] != "Restored"]
        for _, r in d.iterrows():
            code = r.get("Activity Code")
            rows.append(
                {
                    "agency": ag.upper(),
                    "id": str(r["Award ID"]),
                    "code": code if isinstance(code, str) else "",
                    "field": r.get(fld) if isinstance(r.get(fld), str) else "",
                    "title": str(r["Grant Title"]),
                    "abstract": str(r[ab]) if pd.notna(r[ab]) else "",
                    "status": r["Detailed Status"],
                    "left": r["Funds Remaining Before Disruption"],
                    "org": r["Grantee Organization"],
                    "state": r.get("Grantee State", ""),
                    "disrupted": str(r.get("Earliest Disruption", ""))[:10],
                    "link": next(
                        (
                            r[c]
                            for c in ["RePORTER", "NSF.gov", "TAGGS", "USAspending"]
                            if c in r and isinstance(r[c], str)
                        ),
                        "",
                    ),
                }
            )
    return pd.DataFrame(rows)


def main():
    df = load()
    t = (df.title + " " + df.abstract).str.lower()
    for k, rx in [("omics", OMICS), ("pub", PUB), ("comp", COMP), ("neg", NEG)]:
        df[k] = t.str.count(rx)
    df["training"] = df.code.str.match(TRAIN_CODE) | df.title.str.contains(
        TRAIN_TXT, case=False, regex=True
    )
    df["score"] = (
        2 * df.omics.clip(upper=4)
        + 3 * df.pub.clip(upper=4)
        + df.comp.clip(upper=3)
        - 0.7 * df.neg.clip(upper=6)
    )
    df.drop(columns=["abstract"]).to_csv(f"{W}/data/directory/screen.csv", index=False)
    df.to_pickle(f"{W}/data/directory/screen.pkl")
    c = df[~df.training]
    print(len(df), "still cut;", int(df.training.sum()), "training/education")
    for thr in [2, 3, 4, 5, 6, 8]:
        print(thr, int((c.score >= thr).sum()), (c[c.score >= thr].agency.value_counts().to_dict()))


if __name__ == "__main__":
    main()
