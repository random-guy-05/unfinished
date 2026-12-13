# Unfinished

[Website](https://random-guy-05.github.io/unfinished/) · [Grant directory](https://random-guy-05.github.io/unfinished/#grants) · [GitHub](https://github.com/random-guy-05/unfinished) · [Pitch deck](pitch/Unfinished_pitch.pdf)

## How does your project connect to “After the headlines”?

After the headlines about the 2025 NIH funding cuts faded, I kept wondering what happened to the experiments those grants were supposed to fund. With Unfinished, we went back to the proposals to see which questions we could still investigate using public data.

## Project description

I’ve used public datasets to study heart disease. When I read about the funding cuts, I wondered whether someone else’s data might already hold part of the answer to a question in one of those grants.

That depends on the question. If you’re building a device to detect heart disease, you need the hardware to test it. If you’re trying to find out how far families have to drive to a heart clinic, public records can get you started.

We built Unfinished to help people find those opportunities. We reviewed 2,951 grants across four federal agencies. For 31, we found a way to address a research aim with public data. For another 179, we could address part of one. You can search by project, institution or grant number and read our reasoning for each decision.

We tried it with a UC Davis fellowship on atrial fibrillation. The researchers proposed stretching engineered heart tissue to see whether strain activates an inflammation sensor called NLRP3. They planned to use heart muscle cells and fibroblasts. We wanted to know which cells in human hearts carry the RNA for that sensor.

We analyzed 835,551 cells and nuclei from 147 donors. In the three studies that measured nuclei, 62–78% of NLRP3 RNA came from macrophages, immune cells the model left out.

On the website, you can switch the macrophage signal on and off to see where it overlaps with NLRP3 RNA in heart tissue. We still need a lab to test whether strain activates the sensor. I’d start by comparing two versions of the proposed model under the same strain, one with macrophages and one without.

## Background research

We used Grant Witness to find affected awards and NIH RePORTER to read the [UC Davis fellowship abstract](https://reporter.nih.gov/project-details/10843764). The recorded termination came after the planned end date, so we don’t know how much of the experiment the lab completed.

[Hulsmans and colleagues](https://doi.org/10.1126/science.abq3061) had already linked macrophages to atrial fibrillation. What interested us was how that work might affect the choice of cells in this experiment.

We estimated how much stray immune RNA could account for the signal in each donor’s heart muscle sample. We also checked 14 tissue sections. Eight had enough NLRP3 RNA to analyze, and in all eight, areas with stronger macrophage markers tended to have more NLRP3 RNA. A single spot can contain several cells, so the maps alone can’t identify which cell produced it.

## Tools and AI disclosure

We used Python, Scanpy, AnnData, pandas, statsmodels and SciPy for the analysis. The site uses HTML, CSS and JavaScript. We built the slides with PptxGenJS and exported the PDF with LibreOffice.

I used Claude Code and OpenAI Codex for programming, analysis, literature review and presentation materials. My [AI disclosure](https://github.com/random-guy-05/unfinished/blob/main/AI_USAGE.md) explains what each tool did and which decisions I made.

## Before submitting

- Confirm the team roster and contact details.
- Record the [website demo](DEMO.md) and paste its public video link into the form.
- Open the video, website and repository in a signed-out browser to check that the judges can access them.
