# Submission: Unfinished

Everything here is ready to paste into the submission form.

## Project name

Unfinished

## Tagline

We picked up a heart grant NIH cut in 2025 and finished the part public data can do.

## Links

- **Repo:** https://github.com/random-guy-05/unfinished
- **Live page:** https://random-guy-05.github.io/unfinished/
- **Deck:** https://github.com/random-guy-05/unfinished/blob/main/pitch/Unfinished_pitch.pdf
- **Demo video:** [paste link after upload]

## One-sentence problem

Cut research grants leave open scientific questions that nobody tracks, and some of them can be answered today with data that is already public.

## Connection to "After the headlines" (two sentences)

The 2025 NIH grant terminations were front-page news for a few weeks, and then the story moved on, even though 43 heart grants were never reinstated. Unfinished goes back to those grants after the headlines, picks one up, and finishes the part that public data can answer.

## Project description

<!-- 1,705 characters (limit 2,000) -->

In 2025 NIH froze or terminated about 5,600 grants. The news moved on, and most heart grants quietly came back, but 43 are still cut. We read all 43 and asked which ones have an aim that public data can test today. Three did.

We picked up F31HL168956, a UC Davis fellowship on what starts atrial fibrillation, terminated in August 2025. Its premise: pressure switches on the NLRP3 inflammasome inside atrial heart-muscle cells, which scars the tissue and starts AF.

We tested that premise in 147 people across four public single-cell atlases (835,551 nuclei and cells) and 14 tissue sections. Macrophages make 62–78% of atrial NLRP3; heart muscle makes 4–8%. The NLRP3 that does appear in heart-muscle nuclei sits right at each person's background leakage level (0.7–0.9×), while genes heart muscle really makes clear that line by up to 38×. Nothing changes with AF: 0 of 32 tests. In tissue, NLRP3 follows macrophages in 8 of 8 sections, never heart muscle, and in diseased atria it also gathers in scarred patches (a lead).

The grant's engineered atrial tissue had heart muscle and fibroblasts but no macrophages: the cell that makes NLRP3 was missing from the experiment built to test it. So we hand it back with a concrete next step: add macrophages, and stain human atria for NLRP3 protein to settle RNA vs protein.

Limits we state up front: this is RNA, not protein; no atlas records blood pressure; AF cases are long-standing. Macrophage NLRP3 was already known; the new part is the direct, per-person, contamination-controlled test of this grant's premise. Everything is public and rerunnable, and the live page shows every cut heart grant with a verdict, so the next one can be picked up too.

## Built with

Python (scanpy, anndata, pandas, statsmodels, scipy, matplotlib), CZ CELLxGENE Census, NCBI E-utilities, NIH RePORTER API, Grant Witness, static HTML/JS, PowerPoint. AI: Claude Code (see AI_USAGE.md).

## Team

[Team name] · [names] · [contact]

## Before you submit

- [ ] Fill in team name, names and contact here, in README.md, and on deck slides 1 and 12 (`[Team name]` in `pitch/deck.js`, then `cd pitch && npm i pptxgenjs && node deck.js`)
- [ ] Record the demo video from DEMO.md, upload it (YouTube unlisted or Loom), paste the link here and in README.md
- [ ] Open the live page and repo link in a private window to confirm they are public
- [ ] Submit with time to spare and confirm receipt
