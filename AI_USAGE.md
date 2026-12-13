# AI usage

The rules ask every team to say which AI tools were used and how.

| Tool | What we used it for |
|---|---|
| OpenAI Codex | Redesigned the website and pitch deck, implemented the interactive tissue viewer and grant directory, checked displayed results against repository data, and revised the submission and demo copy. |
| **Claude Code** (Anthropic, model Claude Opus 5.5, in the Claude desktop app) | Wrote and ran nearly all of the code in `scripts/`: pulling the grant tables, the RePORTER and NCBI lookups, the single-cell and spatial analyses, the statistics, and the build scripts. Built the live page (`site/`), the deck (`pitch/`), and drafted this README, SUBMISSION.md and DEMO.md. |
| Claude connectors (PubMed) | Literature checks: what is already known about NLRP3 in atrial fibrillation, so we could say what is and isn't new. |

## My role in Unfinished

I chose to focus on cardiology because I’ve used public datasets in my own cardiovascular research. When I read about the NIH funding cuts, I wanted to know how much of an affected project I could investigate with data that other researchers had already shared.

I pushed for a different grant twice before settling on the UC Davis fellowship (F31HL168956). What interested me was a decision in the proposal itself. The researchers planned to study inflammation in tissue made of heart muscle cells and fibroblasts. I wanted to know which cells in human atria carried the RNA for the sensor they planned to study.

I reviewed the results and asked for a second check using tissue sections. The single-nucleus data told us which cells carried NLRP3 RNA, but they lost the information about where those cells sat. I wanted to see whether areas with stronger macrophage signals also contained more NLRP3 RNA.

I also decided how to present the evidence. When the group averages made the difference between donors with and without atrial fibrillation look more convincing than the statistics supported, I asked to replace the table with a plot showing individual donors. I wanted judges to see how much the two groups overlapped. I also kept the conclusion focused on what the RNA data could support. Whether strain activates the NLRP3 protein remains an open question for the lab.

## How we kept the AI honest

- Every number on the page and in the deck comes from a script in this repo, with results saved in `data/analysis/`.
- Tests are per person (pseudobulk), with multiple-testing correction, and a positive control for the contamination test.
- Limits and prior work are stated next to the results, not buried.
