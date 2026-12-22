# Reproducing Unfinished

[Grant directory](https://random-guy-05.github.io/unfinished/#grants) · [Contributions](../AI_USAGE.md) · [Saved analyses](../data/analysis/) · [Review decisions](../data/directory/)

Run commands from the repository root. Inspect the saved results without downloading the roughly 10 GB of raw data. To rerun the analyses, put the required inputs under `data/`. Some scripts fetch data directly. Others expect the files listed below.

| Data | Where | Used by |
|---|---|---|
| Grant Witness NIH table | https://grantwitness.org/nih (CSV export in `data/nih-grants-all.csv`) | `screen_nih_candidates.py`, `merge_grant_records.py`, `cardio_funnel.py` |
| NIH RePORTER | https://api.reporter.nih.gov/ | `fetch_nih_awards.py`, `fetch_nih_awards_batch.py` |
| PubMed / GEO links | NCBI E-utilities | `fetch_publication_links.py`, `geo_summary.py`, `check_geo_authorship.py` |
| Ellinor lab left atria, 34 people, AF vs no AF | [GSE255612](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE255612) | `load_gse255612.py` |
| Hulsmans 2023, CAREBANK and PERIHEART | CZ CELLxGENE Census `2025-11-08` (dataset IDs in `pull_af_census.py`) | `pull_af_census.py` |
| Heart Cell Atlas Visium, healthy atria | CELLxGENE datasets `adf0db98-05e8-4834-8ae5-a93e91f56fce`, `affa05cf-6f7a-4868-87d9-a33664680139` ([Kanemaru et al., *Nature* 2023](https://doi.org/10.1038/s41586-023-06311-1)) in `data/spatial/` | `analyze_spatial.py` |
| Remodeled right atrial appendage, Visium | [GSE331446](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE331446) in `data/spatial/GSE331446/` | `analyze_spatial.py` |
| COVID-19 autopsy hearts (second grant) | [GSE171668](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE171668), CELLxGENE | `process_delorey.py`, `analyze_covid_heart.py` |

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Screen NIH awards and collect both caches before merging.
python scripts/screen_nih_candidates.py
python scripts/fetch_nih_awards_batch.py
python scripts/fetch_publication_links.py
python scripts/merge_grant_records.py
python scripts/check_geo_authorship.py
python scripts/cardio_funnel.py

# Analyze the UC Davis research question
python scripts/pull_af_census.py
python scripts/load_gse255612.py
python scripts/analyze_af.py ellinor carebank hulsmans periheart
python scripts/analyze_spatial.py   # -> data/analysis/spatial_nlrp3.json
```

The atrial analysis requires one or more study names. It checks all input paths before writing results. The 20-nucleus minimum applies to donor-level expression summaries. Pooled tissue shares include every nucleus. When every observation has the same value, the two-sided rank test returns 1 because every permutation ties.

Run `python -m unittest discover -s tests` for synthetic donor and grant checks. The grant tests simulate RePORTER and NCBI responses without contacting either service.

For the four-agency directory, [screen_agency_grants.py](../scripts/screen_agency_grants.py) reads a Grant Witness CSV for each agency. [build_directory.py](../scripts/build_directory.py) combines the screening results and review decisions. To rebuild the site from the saved results and review notes, run `python scripts/build_site_af.py`. This uses the [saved directory](../data/directory/directory.json) and does not require the raw agency exports. The build preserves the original analysis date (2026-12-12). Use `--snapshot-date YYYY-MM-DD` for a new analysis. The separate candidate list in `site/grants.json` stays independent of the analysis build.

To compare every byte of the published analysis and validate the grant directory without writing files, run

```sh
python scripts/build_site_af.py --check
python scripts/check_site.py
```

To preview the JSON elsewhere, use `python scripts/build_site_af.py --output-dir /tmp/unfinished-preview`. The separate [candidate exporter](../scripts/export_grant_candidates.py) requires the original NIH export and scored grants.

The repository also includes scripts from earlier investigations, including `analyze_gse266988.py` and `analyze_gse209664.py` (a lung grant), and the COVID-heart scripts (`analyze_maatz.py`, `process_delorey.py`, `analyze_covid_heart.py`, `klf2_checks.py`, `check_ts02.py`).

## GSE209664 lung data

Place the Seurat object at `data/geo/GSE209664/obj.rds`. From the repository root, run `Rscript scripts/extract_gse209664.R` with SeuratObject and Matrix installed. The script selects cells labeled `endothelium` and writes counts, gene names and cell metadata to `data/geo/GSE209664/ec/` for `scripts/analyze_gse209664.py`.

Run `Rscript tests/test_endothelial_cells.R` to check cell ordering and missing labels on synthetic counts.

## Grant counts

The **Broader candidate list** opens a separate [632-record file](../site/grants.json) from an earlier search. It includes publication and dataset counts. Don’t add those records to the 2,951 reviews.

Our original NIH search covered 5,590 awards affected by funding disruptions, including 383 related to heart research. The [saved analysis](../data/analysis/cardio_funnel.json) counted 43 heart awards still disrupted. Applying the same criteria to the [cardiovascular export](../data/cardio_disrupted_all.csv) gives 45 unique awards. We don’t have the original full export to reconcile that difference.

The project began at Blind Spot Hackathon 2026 without pre-existing project code. The site uses Public Sans and [Gray’s Anatomy, plate 496](https://commons.wikimedia.org/wiki/File:Gray496.png). The [MIT license](../LICENSE) covers the code. Data retain their original terms.
