# Unfinished

[Explore the grant directory](https://random-guy-05.github.io/unfinished/#grants) · [Read the heart study](https://random-guy-05.github.io/unfinished/)

Which questions can researchers still investigate with public data after a grant loses funding? This project pairs a review of 2,951 disrupted awards with a study of NLRP3 expression in human atrial tissue.

[Study findings](#what-we-checked) · [Directory criteria](#whats-in-the-directory) · [Reproduction guide](docs/reproduction.md) · [AI disclosure](AI_USAGE.md)

## Why I started

When I heard the Blind Spot Hackathon theme, “After the headlines,” I thought about the 2025 NIH funding cuts. I knew where to look up a grant and see how much money it had lost. I had a harder time finding out what someone could still do about the question the researchers had asked.

I’d used public datasets in my own heart research, so I started there.

## Try it with one grant

Search for **HL168956** in the [directory](https://random-guy-05.github.io/unfinished/#grants). It’s a UC Davis fellowship on atrial fibrillation, an irregular heart rhythm.

The researchers wanted to know whether strain on the atrium could switch on an inflammation sensor called NLRP3. They proposed growing tissue from heart muscle cells and fibroblasts. Reading the [abstract](https://reporter.nih.gov/project-details/10843764), I kept coming back to that choice of cells. Which cells in a human atrium carry the RNA for NLRP3?

We looked at 835,551 cells and nuclei from 147 people across four public studies. Three studies let us compare heart muscle nuclei with macrophages, a type of immune cell. **Macrophages accounted for 62–78% of NLRP3 RNA. Heart muscle accounted for 4–8%.** The proposed model left out macrophages.

[Open the tissue maps](https://random-guy-05.github.io/unfinished/#summary) and turn off the macrophage layer. The dark dots mark spots where we found NLRP3 RNA. Turn the layer back on to see where those spots fall.

## What we checked

**Could stray RNA explain the signal in heart muscle?** We used six immune markers to estimate the background for each donor. In all three studies, median NLRP3 levels in heart muscle were at or below that estimate. A comparison gene, GSDMD, came through well above it. We still can’t rule out low NLRP3 expression in some cells.

**Did the pattern hold up in tissue?** Eight of the 14 sections had enough NLRP3 RNA to analyze. In all eight, spots with stronger macrophage markers tended to contain more NLRP3 RNA. Each spot can include several cells, neighboring spots share features, and different labs produced the healthy and remodeled samples. I’d be cautious about comparing the two maps directly.

**Did people with atrial fibrillation have more NLRP3 RNA?** We compared 18 people with established atrial fibrillation and 16 without it. Across eight genes and four cell types, none of the 32 comparisons reached significance after correction. The smallest adjusted p-value was 0.65. With 34 people, we could miss smaller differences. We also can’t say what happens when the condition first develops or after surgery.

## The experiment I’d try next

[Hulsmans and colleagues](https://doi.org/10.1126/science.abq3061) had already linked macrophages to atrial fibrillation. [A mouse study](https://pubmed.ncbi.nlm.nih.gov/38357791/) also implicated NLRP3 in immune cells. Our question was how those findings might change the design of this particular experiment.

I’d compare two versions of the proposed tissue under the same load and include macrophages in just one. Other researchers have already [grown cardiac tissue with macrophages](https://pubmed.ncbi.nlm.nih.gov/41151577/). I’d also look for NLRP3 protein and ASC specks in human atria alongside markers for macrophages and heart muscle cells.

The public datasets don’t include blood pressure measurements, and RNA alone can’t tell us whether the protein activates. That part of the fellowship’s question is still open.

This is an independent analysis. We haven’t contacted the fellow or published anything on the lab’s behalf. The award’s planned end date was July 31, 2025. The record lists termination on August 28. Those dates don’t tell us which experiments the lab completed.

## What’s in the directory?

In December 2026, Grant Witness listed 2,951 awards across NIH, NSF, CDC and AHRQ as still disrupted. We reviewed all of them. The [review notes](data/directory/directory.csv) explain what we thought someone could do with public data.

| Directory filter | Awards | What it means |
|---|---:|---|
| Public data available | 31 | We found a way to address at least one research aim. |
| Partly feasible | 179 | Public data could answer part of a question. Other parts still need the original team, restricted records or new experiments. |
| Needs other resources | 2,741 | We couldn’t identify an aim we could address with public data alone. |

The **Broader candidate list** opens a separate [632-record file](site/grants.json) from an earlier search. It includes publication and dataset counts. Don’t add those records to the 2,951 reviews.

Our original NIH search covered 5,590 awards affected by funding disruptions, including 383 related to heart research. The [saved analysis](data/analysis/cardio_funnel.json) counted 43 heart awards still disrupted. Applying the same criteria to the [cardiovascular export](data/cardio_disrupted_all.csv) gives 45 unique awards. We don’t have the original full export to reconcile that difference.

## Run the website locally

The site reads the JSON files already in this repository. From the project root, run the following command and open [localhost:8000](http://127.0.0.1:8000/).

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
```

The [GitHub Pages workflow](.github/workflows/pages.yml) publishes the contents of `site/`.

## Check the published data

Run `python3 scripts/check_site.py` to compare the site with the saved grant reviews. This check uses the Python standard library and requires no downloads. The [reproduction guide](docs/reproduction.md) covers the larger datasets, analysis scripts and site rebuild.

## Credits and disclosure

Claude Code wrote and ran most of the analysis code. The [AI disclosure](AI_USAGE.md) details my contributions and how I used Codex.

I started this project during Blind Spot Hackathon 2026 and brought in no pre-existing project code. The website uses Public Sans. The heart illustration comes from [plate 496 of Gray’s Anatomy (1918)](https://commons.wikimedia.org/wiki/File:Gray496.png).

The code uses the [MIT license](LICENSE). The datasets retain their original licenses.
