# Unfinished

We reviewed 2,951 disrupted grants. For 31, we could investigate at least one aim with public data.

[Explore the grant directory](https://random-guy-05.github.io/unfinished/#grants) · [Read the heart study](https://random-guy-05.github.io/unfinished/) · [Reproduce the analysis](docs/reproduction.md)

## Which cells express NLRP3?

The [UC Davis fellowship](https://reporter.nih.gov/project-details/10843764) (`HL168956`) proposed stretching tissue grown from heart muscle cells and fibroblasts to study NLRP3 activation. The proposed tissue omitted macrophages.

We analyzed 835,551 cells and nuclei from 147 people across four public studies. In the three that allowed a direct comparison, **macrophages accounted for 62–78% of NLRP3 RNA and heart muscle for 4–8%.**

Across three studies, median NLRP3 expression in heart muscle fell at or below our estimate of stray RNA. In all eight [tissue sections](https://random-guy-05.github.io/unfinished/#summary) with enough signal to analyze, NLRP3 tracked macrophage markers. Each spot can contain several cells. Different labs processed healthy and remodeled tissue, limiting direct comparisons.

None of the 32 comparisons between donors with and without atrial fibrillation survived multiple-testing correction (18 versus 16 donors, minimum adjusted p = 0.65). The study could miss smaller differences. RNA alone cannot establish protein activation or the effect of blood pressure.

This independent analysis cannot tell us which experiments the original team completed.

## Grant directory

Grant Witness listed these awards as disrupted in December 2026. [Review notes](data/directory/directory.csv) · [Earlier searches and count discrepancies](docs/reproduction.md#grant-counts)

| Directory filter | Awards | What it means |
|---|---:|---|
| Public data available | 31 | At least one aim was feasible. |
| Partly feasible | 179 | Some parts still required the team, restricted data or new experiments. |
| Needs other resources | 2,741 | No aim we could address with public data alone. |

## Check and preview the site

```sh
python3 scripts/check_site.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory site
```

Open [localhost:8000](http://127.0.0.1:8000/). No downloads or packages required for preview.

## Credits and disclosure

Claude Code wrote and ran most of the analysis code. The [AI disclosure](AI_USAGE.md) details my contributions and how I used Codex.

I started this project during Blind Spot Hackathon 2026 and brought in no pre-existing project code. The website uses Public Sans. The heart illustration comes from [plate 496 of Gray’s Anatomy (1918)](https://commons.wikimedia.org/wiki/File:Gray496.png).

The code uses the [MIT license](LICENSE). The datasets retain their original licenses.
