# Unfinished

> Blind Spot Hackathon 2026 · Kickoff phrase: **"After the headlines."**

**Live page:** https://random-guy-05.github.io/unfinished/ · **Pitch deck:** [pitch/Unfinished_pitch.pptx](pitch/Unfinished_pitch.pptx) ([PDF](pitch/Unfinished_pitch.pdf))

Unfinished revisits research questions from NIH awards affected by funding disruptions. The [grant directory](https://random-guy-05.github.io/unfinished/#grants) includes 15 feasibility reviews and a broader list of 632 candidates.

## Case study

We screened 5,590 NIH awards affected by funding disruptions. Our December 2026 analysis counted 383 heart research awards, including 43 still marked as disrupted. Our searchable directory covers all 2,951 still-cut NIH, NSF, CDC and AHRQ awards, each read by hand, in every field; 210 have an aim public data can answer today.

One UC Davis fellowship, F31HL168956, proposed testing whether strain on heart tissue activates an inflammation sensor called NLRP3 and contributes to atrial fibrillation. Its engineered tissue would contain heart muscle cells and fibroblasts. We asked which cells carry NLRP3 RNA in human atria.

We analyzed 835,551 cells and nuclei from 147 people across four public studies. In the three studies that measured nuclei, macrophages accounted for 62–78% of NLRP3 RNA and heart muscle for 4–8%. Median heart muscle levels stayed within the background we estimated from immune RNA in each donor’s sample. In all eight tissue sections with enough signal to analyze, NLRP3 rose with macrophage markers.

The proposed model left out macrophages. We suggest comparing models with and without them under the same load. The public data cannot establish whether strain activates the protein. Our interactive tissue maps and donor results let readers examine the evidence for that next experiment.

The fellowship’s planned end date was July 31, 2025. Its record lists termination on August 28, 2025. We do not know which experiments the lab completed. This is an independent analysis.

The [saved screen](data/analysis/cardio_funnel.json) reports 43 disrupted heart awards. Applying the same cardiac criteria to the separate cardiovascular CSV in this repository yields 45 unique awards. The original full Grant Witness snapshot is absent, so the two counts remain unreconciled. The directory labels its reviewed subset separately.

In the left atrial cohort, none of 32 comparisons between 18 people with established AF and 16 controls reached significance after multiple-testing correction (minimum adjusted p = 0.65). This sample cannot exclude smaller effects.

## What's already known, and what we can't show

**Already known:** macrophages carry NLRP3; myeloid NLRP3 drives AF in mice ([*Circulation* 2024](https://pubmed.ncbi.nlm.nih.gov/38357791/)); recruited macrophages drive AF ([Hulsmans et al., *Science* 2023](https://doi.org/10.1126/science.abq3061)).

**New here:** a direct test of this grant's premise. Heart-muscle NLRP3 is at contamination level in three single-nucleus cohorts, measured against each person's own leakage, with a built-in positive control.

**Limits:**
- This is all RNA. It cannot rule out NLRP3 protein or its activation in heart muscle (the 2018 paper stained for protein).
- No atlas records blood pressure, so the "pressure" half of the hypothesis is untested.
- AF cases here are long-standing. Early or post-surgical AF may differ.
- Visium spots mix several cells; neighbouring spots aren't independent, so spatial p-values are optimistic; healthy and remodeled sections come from different labs.
- We have not contacted the fellow yet. Nothing here is published on anyone's behalf.

## Handing it back

1. **To the fellow:** add macrophages to the engineered atrial tissue. Heart–macrophage assembloids already exist ([*Cell Stem Cell* 2025](https://pubmed.ncbi.nlm.nih.gov/41151577/)).
2. **To any lab with atrial tissue:** stain human atria for NLRP3 and ASC specks alongside macrophage and heart-muscle markers. This would help locate the protein.
3. **To us:** the next cut grant.

## Data

All public. Raw data is not in this repo (about 10 GB); scripts download or expect it under `data/`.

| Data | Where | Used by |
|---|---|---|
| Grant Witness NIH table | https://grantwitness.org/nih (CSV export → `data/nih-grants-all.csv`) | `filter.py`, `score.py`, `cardio_funnel.py` |
| NIH RePORTER | https://api.reporter.nih.gov/ | `reporter.py`, `reporter_batch.py` |
| PubMed / GEO links | NCBI E-utilities | `link.py`, `geo_summary.py`, `provenance.py` |
| Ellinor lab left atria, 34 people, AF vs no AF | [GSE255612](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE255612) | `load_gse255612.py` |
| Hulsmans 2023; CAREBANK; PERIHEART | CZ CELLxGENE Census `2025-11-08` (dataset IDs in `pull_af_census.py`) | `pull_af_census.py` |
| Heart Cell Atlas Visium, healthy atria | CELLxGENE datasets `adf0db98-05e8-4834-8ae5-a93e91f56fce`, `affa05cf-6f7a-4868-87d9-a33664680139` ([Kanemaru et al., *Nature* 2023](https://doi.org/10.1038/s41586-023-06311-1)) → `data/spatial/` | `analyze_spatial.py` |
| Remodeled right atrial appendage, Visium | [GSE331446](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE331446) → `data/spatial/GSE331446/` | `analyze_spatial.py` |
| COVID-19 autopsy hearts (second grant) | [GSE171668](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE171668), CELLxGENE | `process_delorey.py`, `analyze_covid_heart.py` |

Results from our run are committed in [`data/analysis/`](data/analysis/) (per-dataset JSON, logs) so they can be checked without rerunning.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. cut grants -> candidates
python scripts/filter.py && python scripts/reporter_batch.py && python scripts/score.py
python scripts/link.py && python scripts/provenance.py && python scripts/cardio_funnel.py

# 2. the AF fellowship
python scripts/pull_af_census.py
python scripts/load_gse255612.py
python scripts/analyze_af.py        # -> data/analysis/af_*.json
python scripts/analyze_spatial.py   # -> data/analysis/spatial_nlrp3.json

# 3. the page
# The checked-in JSON files support local preview without downloading raw data.
python -m http.server -d site 8000
```

`site/` is deployed to GitHub Pages by `.github/workflows/pages.yml`.

Scripts for grants we looked at and set aside are kept for the record: `analyze_gse266988.py` and `analyze_gse209664.py` (a lung grant), and the COVID-heart scripts (`analyze_maatz.py`, `process_delorey.py`, `analyze_covid_heart.py`, `klf2_checks.py`, `check_ts02.py`).

## Repo layout

```
scripts/         data pipeline and analyses (Python)
data/analysis/   results from our run (JSON, CSV, logs)
data/*.csv       grant candidates and the cardiology slice
site/            the live page (static HTML + JSON)
pitch/           deck (.pptx/.pdf), its build script (deck.js) and assets
SUBMISSION.md    paste-ready submission text
DEMO.md          2-minute demo video script
AI_USAGE.md      which AI tools we used and how
```

## AI use

See [AI_USAGE.md](AI_USAGE.md).

## Pre-existing code declaration

None. All code, results, the page and the deck in this repository were written during the hackathon, on 2026-12-12. The page serves Public Sans locally. Anatomical plates 493 and 496 come from Gray’s Anatomy (1918). To rebuild the PDF and PowerPoint with LibreOffice (soffice on PATH), run `cd pitch && npm install && npm run build`. All data is public and credited above.

## License

Code: MIT (see [LICENSE](LICENSE)). Data belongs to its original sources.
