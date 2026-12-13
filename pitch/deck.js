// Run from pitch/ with npm install && node deck.js
const pptxgen = require("pptxgenjs"),
  PDF = require("pdfkit"),
  fs = require("fs");
const pres = new pptxgen(),
  pdf = new PDF({ size: [960, 540], autoFirstPage: false, margin: 0 });
pres.layout = "LAYOUT_WIDE";
pres.title = "Unfinished";
pdf.pipe(fs.createWriteStream("Unfinished_pitch.pdf"));
const ink = "10283F",
  paper = "FFFFFF",
  red = "B43320",
  accent = "FFAA96";
let slide, fg, hi;
function page(note, source, dark = false) {
  slide = pres.addSlide();
  fg = dark ? paper : ink;
  hi = dark ? accent : red;
  const bg = dark ? ink : paper;
  slide.background = { color: bg };
  pdf
    .addPage()
    .rect(0, 0, 960, 540)
    .fill("#" + bg);
  slide.addNotes(note + "\n\nSources\n" + source);
}
function t(str, x, y, w, size, style = "", color = fg, url) {
  const face = "Arial",
    bold = style === "b" || style === "title";
  pdf
    .font(
      face === "Arial"
        ? bold
          ? "Helvetica-Bold"
          : "Helvetica"
        : "Times-Roman",
    )
    .fontSize(size)
    .fillColor("#" + color);
  const lines = [];
  for (const paragraph of str.split("\n")) {
    let line = "";
    for (const word of paragraph.split(" ")) {
      if (line && pdf.widthOfString(line + " " + word) > w * 0.97) {
        lines.push(line);
        line = "";
      }
      line += (line ? " " : "") + word;
    }
    lines.push(line);
  }
  lines.forEach((line, i) => {
    const top = y + i * size * 1.23;
    if (top + size > 540 || pdf.widthOfString(line) > w) throw Error(line);
    pdf.text(line, x, top, { lineBreak: false, link: url });
    slide.addText(line, {
      x: x / 72,
      y: (top - size * 0.1) / 72,
      w: w / 72,
      h: (size * 1.3) / 72,
      fontSize: size,
      fontFace: face,
      margin: 0,
      wrap: false,
      valign: "top",
      bold,
      color,
      objectName: style === "title" ? "Title" : line.slice(0, 30),
      ...(url ? { hyperlink: { url } } : {}),
    });
  });
}
function art(file, x, y, w, h) {
  const path = "assets/" + file;
  slide.addImage({ path, x: x / 72, y: y / 72, w: w / 72, h: h / 72 });
  pdf.image(path, x, y, { width: w, height: h });
}
function foot(str) {
  t(str, 52, 498, 872, 11, "", fg);
}
function title(str) {
  t(str, 52, 46, 875, 35, "title");
}
function data(rows, widths, x, y, height) {
  slide.addTable(
    rows.map((row, i) =>
      row.map((text, j) => ({
        text,
        options: {
          align: j ? "right" : "left",
          bold: !i || j === 1,
          color: i && j === 1 ? red : ink,
        },
      })),
    ),
    {
      x: x / 72,
      y: y / 72,
      w: widths.reduce((a, b) => a + b) / 72,
      colW: widths.map((w) => w / 72),
      rowH: height / 72,
      fontFace: "Arial",
      fontSize: 18,
      margin: 0,
      fill: paper,
      border: { type: "none" },
      autoPage: false,
      valign: "middle",
    },
  );
  rows.forEach((row, i) => {
    let a = x;
    row.forEach((v, j) => {
      pdf
        .font(!i || j === 1 ? "Helvetica-Bold" : "Helvetica")
        .fontSize(18)
        .fillColor("#" + (i && j === 1 ? red : ink))
        .text(v, a, y + i * height + height / 2 - 9, {
          width: widths[j],
          align: j ? "right" : "left",
        });
      a += widths[j];
    });
  });
}
const grant = "https://reporter.nih.gov/project-details/10843764",
  repo = "https://github.com/random-guy-05/unfinished",
  site = "https://random-guy-05.github.io/unfinished/";
page(
  "What can we still learn from a heart research award after its funding status changes?",
  grant + "\nGSE331446, section 9A",
);
t("BLIND SPOT 2026     /     AFTER THE HEADLINES", 52, 49, 460, 13, "b", hi);
t("Unfinished", 48, 168, 459, 76, "title");
t(
  "Revisiting an NIH fellowship on inflammation and atrial fibrillation",
  52,
  285,
  402,
  25,
);
art("map0.png", 496, 55, 422, 410);
foot(
  "Human right atrium, section 9A. Red marks stronger macrophage signal. Dark dots mark NLRP3 RNA.",
);
page(
  "Our archive distinguishes the screening count from the subset with written notes. A disruption record cannot establish that a lab stopped work.",
  "Grant Witness NIH, data/analysis/cardio_funnel.json and site/data.json",
);
title("Which questions could we revisit?");
t("43", 48, 142, 330, 152, "title", hi);
t("heart awards still listed as disrupted in our analysis", 52, 324, 330, 24);
t(
  "We screened 5,590 NIH grants that faced funding disruptions. Of those, 383 involved heart research.",
  425,
  157,
  470,
  24,
);
t(
  "We published feasibility notes on 15 awards. Two had questions we could investigate with public data, including a UC Davis fellowship.",
  425,
  303,
  475,
  22,
);
foot(
  "Grant Witness and Unfinished grant screen, December 2026. The index includes a selected subset of awards.",
);
page(
  "The planned end predates the recorded termination. We cannot infer which experiments the team completed.",
  grant,
  true,
);
t("UC DAVIS     /     F31HL168956", 52, 52, 700, 15, "b", hi);
t(
  "Can strain on the atrium trigger an irregular heartbeat?",
  50,
  119,
  855,
  48,
  "title",
);
t(
  "The fellowship proposed testing whether strain activates an inflammation sensor called NLRP3 in engineered heart tissue.",
  52,
  294,
  800,
  24,
);
t(
  "The model included heart muscle cells and fibroblasts.",
  52,
  404,
  844,
  24,
  "b",
  hi,
);
foot(
  "NIH RePORTER and Grant Witness. Planned end July 31, 2025. Recorded termination August 28, 2025.",
);
page(
  "The three studies below cover 135 donors. Hulsmans measured whole cells in another 12 people and had no comparable muscle group.",
  repo + "/blob/main/site/data.json",
);
title("Most NLRP3 RNA came from macrophages");
t(
  "We analyzed 835,551 cells and nuclei from 147 people. Three studies let us compare immune cells with heart muscle directly.",
  52,
  120,
  850,
  21,
);
data(
  [
    ["Study", "Macrophages", "Heart muscle", "Other cells"],
    ["Ellinor", "62.3%", "6.3%", "31.4%"],
    ["CAREBANK", "78.1%", "3.6%", "18.3%"],
    ["PERIHEART", "65.5%", "8.1%", "26.4%"],
  ],
  [215, 206, 212, 182],
  52,
  204,
  50,
);
t("The proposed tissue model left out macrophages.", 52, 433, 855, 23, "b", hi);
foot(
  "Share of NLRP3 transcripts in each single-nucleus study. The fourth study, Hulsmans, measured whole cells.",
);
page(
  "A ratio near one is compatible with contamination. This test cannot exclude low expression in particular cells.",
  repo + "/tree/main/data/analysis",
);
title("Could stray RNA explain the muscle signal?");
t(
  "We estimated how much immune RNA mixed into each donor’s heart muscle sample using six immune markers.",
  52,
  120,
  852,
  21,
);
data(
  [
    ["Study", "NLRP3", "GSDMD"],
    ["Ellinor", "0.7×", "2.5×"],
    ["CAREBANK", "0.9×", "37.6×"],
    ["PERIHEART", "0.9×", "27.7×"],
  ],
  [175, 115, 130],
  52,
  214,
  52,
);
t("1×", 536, 213, 310, 60, "title", hi);
t(
  "matches estimated background. NLRP3 stayed below that level at the median. The comparison gene GSDMD cleared it in every study.",
  538,
  297,
  356,
  20,
);
foot(
  "Median donor ratios in heart muscle nuclei. Ellinor, CAREBANK and PERIHEART single-nucleus data.",
);
page(
  "We limited this comparison to the left atrial cohort. We cannot infer equivalence or rule out a role at onset.",
  repo + "/blob/main/data/analysis/af_ellinor.json",
);
title("Did expression differ with atrial fibrillation?");
t("0 of 32", 48, 161, 420, 102, "title", hi);
t(
  "comparisons reached statistical significance after correction.",
  52,
  300,
  378,
  23,
);
t(
  "We compared 18 people with atrial fibrillation and 16 without it across eight genes and four cell types.",
  493,
  164,
  407,
  23,
);
t(
  "This small study could miss a difference, especially early in the disease.",
  493,
  334,
  407,
  21,
);
foot(
  "Ellinor left atrial cohort, GSE255612. The smallest Benjamini–Hochberg adjusted p-value was 0.65.",
);
page(
  "The association was positive in all eight sections with sufficient signal. The spots contain multiple cells and neighboring spots are correlated.",
  repo + "/blob/main/data/analysis/spatial_nlrp3.json",
);
title("The tissue maps tell a similar story");
art("map1.png", 45, 130, 424, 330);
t("8 of 14 sections", 505, 138, 405, 39, "title", hi);
t(
  "had enough NLRP3 to analyze. In all eight, areas with more macrophage markers also had more NLRP3 RNA.",
  507,
  211,
  386,
  21,
);
t(
  "Several cells share each spot, so a map cannot identify the source cell on its own.",
  507,
  357,
  386,
  19,
);
foot(
  "Healthy right atrium, Heart Cell Atlas HCAHeartST10238251. Red indicates macrophage signal. Dark dots mark NLRP3.",
);
page(
  "Our result raises a question about model design. The atlases lack blood pressure measurements and RNA does not establish protein activation.",
  grant + "\n" + repo,
  true,
);
t("PROPOSED FOLLOW-UP", 52, 52, 790, 15, "b", hi);
t("What changes when we add macrophages?", 50, 110, 805, 51, "title");
t(
  "Compare tissue models with and without macrophages under the same load. Stain human atrial tissue to see which cells carry NLRP3 protein.",
  52,
  283,
  835,
  24,
);
t("The RNA data leave the pressure mechanism open.", 52, 410, 850, 22, "b", hi);
t("Explore the study and grant index", 52, 492, 480, 16, "b", fg, site);
t("View code and results on GitHub", 570, 492, 350, 16, "b", fg, repo);
pdf.end();
pres.writeFile({ fileName: "Unfinished_pitch.pptx" });
