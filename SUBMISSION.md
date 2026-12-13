# Unfinished

## Tagline

We revisited an NIH heart fellowship and found a reason to add immune cells to its proposed experiment.

## Problem

Funding records tell us when a grant changed status. They rarely tell us which scientific questions we can still investigate with public data.

## Connection to “After the headlines”

“After the headlines” made me wonder what happened to the experiments behind the 2025 NIH funding cuts. Unfinished follows those grants back to their scientific questions and shows which ones researchers can still investigate with public data.

## Project description

I’ve used public datasets to study heart disease, so when I read about the NIH funding cuts, I wondered whether those same datasets could help answer questions in the affected proposals.

We built Unfinished to make those questions searchable. We screened 5,590 NIH awards and reviewed all 2,951 still-cut grants across NIH, NSF, CDC and AHRQ. You can search by institution, project or award number and see what each study would need. We identified 31 projects where public data could address a research aim and 179 where it could address part of one.

We tried it ourselves with a UC Davis fellowship on atrial fibrillation. The proposed experiment would apply strain to tissue made of heart muscle cells and fibroblasts to see whether it activated an inflammation sensor called NLRP3. We wanted to know which cells in human hearts carry RNA for that sensor.

We analyzed 835,551 cells and nuclei from 147 donors across four public studies. In the three studies that measured nuclei, macrophages accounted for 62–78% of NLRP3 RNA. Heart muscle accounted for 4–8%. The proposed model left out macrophages.

On the site, you can toggle the tissue maps to see where the signals overlap, inspect donor measurements and download the chart data. RNA alone can’t tell us whether strain activates the sensor. It does give us a concrete experiment to propose. Compare the same tissue model with and without macrophages under identical strain.

## Background research

We used Grant Witness and NIH RePORTER to identify affected awards and read the proposal for UC Davis fellowship F31HL168956 (https://reporter.nih.gov/project-details/10843764). Its recorded termination followed the planned end date, so we cannot infer which experiments the lab completed.

Prior work linked macrophages to atrial fibrillation (Hulsmans et al., Science, 2023, https://doi.org/10.1126/science.abq3061). We asked how that evidence bears on the cell types in this specific proposal. We estimated background RNA separately for each donor and checked the pattern in eight of fourteen tissue sections with sufficient signal. Tissue spots can contain several cells, and the datasets lack blood pressure measurements.

## Links

- [Study](https://random-guy-05.github.io/unfinished/)
- [Grant directory](https://random-guy-05.github.io/unfinished/#grants)
- [Pitch PDF](https://github.com/random-guy-05/unfinished/blob/main/pitch/Unfinished_pitch.pdf)
- [Repository](https://github.com/random-guy-05/unfinished)

## Built with

Python, Scanpy, AnnData, pandas, statsmodels, SciPy, CELLxGENE Census, NIH RePORTER, Grant Witness, HTML, CSS, JavaScript, PptxGenJS and LibreOffice. See [AI disclosures](AI_USAGE.md) for Claude Code and OpenAI Codex.

## Submission checklist

- Confirm the team name, contributors and contact information in the entry form.
- Record and upload the [demo](DEMO.md) and add its URL to the form.
- Check the public website and deck after deployment.
