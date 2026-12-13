# Unfinished

> Blind Spot Hackathon 2026 · Kickoff phrase: **"After the headlines."**

**Live page:** https://random-guy-05.github.io/unfinished/ · **Pitch deck:** [pitch/Unfinished_pitch.pptx](pitch/Unfinished_pitch.pptx) ([PDF](pitch/Unfinished_pitch.pdf)) · **Demo video:** _[link]_

In 2025 the NIH froze or terminated about 5,600 research grants. It was front-page news for a few weeks, then the story moved on. Most heart grants were quietly reinstated. **43 were not.** The questions those grants were asking are still sitting there, half answered.

Unfinished finds the cut heart grants that public data can still move forward, picks one up, and does that part of the work in the open, so it can be handed back.

## The problem, in one sentence

Cut research grants leave open scientific questions that nobody tracks, and some of them can be answered today with data that is already public.

## What we did

1. **Found the grants.** We took every NIH grant on [Grant Witness](https://grantwitness.org/nih) (5,590), checked each one against [NIH RePORTER](https://reporter.nih.gov/) to see whether it was really still unfunded, and kept the heart grants: 383 were cut, 43 are still cut (89% came back).
2. **Read all 43.** For each still-cut heart grant we asked one question: does it have an aim that public data can test today? Three did. Every grant gets a verdict and a reason on the [live page](https://random-guy-05.github.io/unfinished/), so the choice can be checked.
3. **Picked one up.** [F31HL168956](https://reporter.nih.gov/project-details/10843764), an NHLBI fellowship at UC Davis on what starts atrial fibrillation (AF). Terminated August 28, 2025, with $15k of $94k unspent. Its premise, from [Yao et al., *Circulation* 2018](https://doi.org/10.1161/CIRCULATIONAHA.118.035202): pressure on the atrium switches on the NLRP3 inflammasome **inside atrial heart-muscle cells**, which scars the tissue and starts AF.
4. **Tested the premise in 147 people.** Four public single-cell atlases of human atria (835,551 nuclei and cells) and 14 tissue sections (27,259 Visium spots). Every test is per person, not per cell.

## What we found

| Question | Answer |
|---|---|
| Which cells make NLRP3 in the human atrium? | **Macrophages: 62–78%** of NLRP3 RNA in all three nucleus atlases. Heart muscle: 4–8%. |
| Is the NLRP3 in heart-muscle nuclei real? | **No, it is leakage.** Measured against each person's own background (six immune-only genes), heart-muscle NLRP3 sits at 0.7–0.9× leakage. Genes heart muscle really makes clear the same test easily (GSDMD up to 38×, IL-18 2–6×), so the test can tell the difference. |
| Does any of it change with AF? | **No.** 18 people with AF vs 16 without, 8 inflammasome genes in 4 cell types: 0 of 32 tests differ (smallest adjusted p = 0.65). Macrophages rise slightly (13.1% vs 10.9% of nuclei). |
| Does tissue agree? | **Yes.** NLRP3 rises with macrophage content in all 8 sections we could test (1.1–2.4× per SD) and never with heart muscle. In remodeled atria it also tracks fibrosis (about 1.5× per SD in 4 of 6 sections). That last part is a lead, not a result. |
| What does this mean for the grant? | Its engineered atrial tissue (heart muscle + fibroblasts) **had no macrophages**, the cell that makes NLRP3. The idea that pressure drives AF through inflammation is still open. The next experiment should include macrophages. |

We also ran a second cut heart grant (U01CA260513 Aim 3, COVID-19 and the heart's blood vessels). Its headline signal traced back to how the control tissue was handled, not to disease. That is on the live page too.

## How this maps to the judging criteria

- **Importance.** AF is the most common sustained heart rhythm disorder. NLRP3 is a drug target with inhibitors in development. If the premise puts NLRP3 in the wrong cell, experiments built on it test the wrong cell.
- **Neglectedness.** Grant Witness tracks the money. Nobody tracks the scientific questions that were dropped. 43 heart grants are still cut and none of their open aims have owners.
- **Tractability.** Everything here ran in one day on public data: 147 people, four atlases, 14 tissue sections. The pipeline is reusable for the next cut grant.
- **Honesty and limitations.** See below. We also say plainly what was already known.

## What's already known, and what we can't show

**Already known:** macrophages carry NLRP3; myeloid NLRP3 drives AF in mice ([*Circulation* 2024](https://pubmed.ncbi.nlm.nih.gov/38357791/)); recruited macrophages drive AF ([Hulsmans et al., *Science* 2023](https://doi.org/10.1126/science.abq3061)).

**New here:** a direct test of this grant's premise. Heart-muscle NLRP3 is at contamination level in four independent cohorts, measured against each person's own leakage, with a built-in positive control.

**Limits:**
- This is all RNA. It cannot rule out NLRP3 protein or its activation in heart muscle (the 2018 paper stained for protein).
- No atlas records blood pressure, so the "pressure" half of the hypothesis is untested.
- AF cases here are long-standing. Early or post-surgical AF may differ.
- Visium spots mix several cells; neighbouring spots aren't independent, so spatial p-values are optimistic; healthy and remodeled sections come from different labs.
- We have not contacted the fellow yet. Nothing here is published on anyone's behalf.

## Handing it back

1. **To the fellow:** add macrophages to the engineered atrial tissue. Heart–macrophage assembloids already exist ([*Cell Stem Cell* 2025](https://pubmed.ncbi.nlm.nih.gov/41151577/)).
2. **To any lab with atrial tissue:** stain human atria for NLRP3 and ASC specks alongside macrophage and heart-muscle markers. That settles RNA vs protein.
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
python scripts/build_site_af.py     # -> site/data.json, site/grants.json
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
pitch/           deck (.pptx/.pdf), its build script, tissue map renders
SUBMISSION.md    paste-ready submission text
DEMO.md          2-minute demo video script
AI_USAGE.md      which AI tools we used and how
```

## AI use

See [AI_USAGE.md](AI_USAGE.md).

## Pre-existing code declaration

None. All code, results, the page and the deck in this repository were written during the hackathon, on 2026-12-12. The deck uses Microsoft PowerPoint's built-in "Editorial" theme; the page uses Google Fonts. All data is public and credited above.

## Team

[Team name] · [names] · [contact]

## License

Code: MIT (see [LICENSE](LICENSE)). Data belongs to its original sources.
