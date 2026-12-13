# How I used AI on Unfinished

I used Claude Code and OpenAI Codex throughout the hackathon. Claude wrote and ran most of the analysis code. Codex helped me turn the results into a website people could explore and a presentation I could give.

## My role

I’ve used public datasets in my own cardiovascular research, so I wanted to try answering a question from a heart grant myself. I asked to change grants twice before settling on the [UC Davis fellowship](https://reporter.nih.gov/project-details/10843764).

What caught my attention was the list of cells the researchers planned to use. If they wanted to study an inflammation sensor, which cells in the human heart carried the RNA for it? And were those cells in their model?

When I reviewed the first results, I wanted to see where the signal showed up in actual tissue. Once you separate the nuclei for sequencing, you lose track of which cells were next to each other. I asked for a second analysis using tissue sections so I could check whether NLRP3 RNA and macrophage markers showed up in the same places.

I also changed how we presented the comparison between people with and without atrial fibrillation. Looking at the first table, I thought the difference between the averages looked pretty convincing. Then I looked at the statistics. I asked for a plot of individual donors so anyone looking at the slide could see how much the groups overlapped.

## What the tools did

**Claude Code** (Claude Opus 5.5 in the Claude desktop app) wrote and ran nearly all the code in [scripts](scripts/). That included collecting grant records, querying NIH RePORTER and NCBI, analyzing RNA and tissue data, running the statistical tests and preparing the results for the site. Claude also built the first website and deck and drafted the project documentation.

I used **Claude’s PubMed connector** to look up what researchers already knew about macrophages, NLRP3 and atrial fibrillation. That helped me narrow the claim I could make about this particular fellowship.

**OpenAI Codex** redesigned the site and slides, built the interactive maps and directory interface, and checked the numbers on screen against the saved results. It also generated the donor plot and helped write and revise the demo, submission answers and Markdown files, including this disclosure.

## What I checked

I reviewed the results and how we described them. For the atrial fibrillation comparison, the unit of analysis was the person. We corrected for 32 comparisons. For the background RNA check, we included another gene, GSDMD, to see whether the method could detect a signal above background.

The distinction I cared most about was what RNA could tell us. These data gave me a reason to suggest adding macrophages to the experiment. I still don’t know whether strain would switch on the protein.

You can inspect the [analysis results](data/analysis/) and [grant reviews](data/directory/directory.csv) directly.
