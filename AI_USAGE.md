# AI usage

The rules ask every team to say which AI tools were used and how.

| Tool | What we used it for |
|---|---|
| OpenAI Codex | Redesigned the website and pitch deck, implemented the interactive tissue viewer and grant directory, checked displayed results against repository data, and revised the submission and demo copy. |
| **Claude Code** (Anthropic, model Claude Opus 5.5, in the Claude desktop app) | Wrote and ran nearly all of the code in `scripts/`: pulling the grant tables, the RePORTER and NCBI lookups, the single-cell and spatial analyses, the statistics, and the build scripts. Built the live page (`site/`), the deck (`pitch/`), and drafted this README, SUBMISSION.md and DEMO.md. |
| Claude connectors (PubMed) | Literature checks: what is already known about NLRP3 in atrial fibrillation, so we could say what is and isn't new. |

## What the humans did

- Set the direction: it had to be cardiology, connected to our own work, and the result had to be real, not a demo.
- Rejected weak candidates and pushed for a different grant twice before settling on F31HL168956.
- Reviewed the results and the claims, and asked for the tissue (spatial) check.
- Decided what goes in the pitch and how to present it.

## How we kept the AI honest

- Every number on the page and in the deck comes from a script in this repo, with results saved in `data/analysis/`.
- Tests are per person (pseudobulk), with multiple-testing correction, and a positive control for the contamination test.
- Limits and prior work are stated next to the results, not buried.
