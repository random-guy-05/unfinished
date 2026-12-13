// Unfinished — hackathon pitch deck, styled to match the live product page.
const pptxgen = require('pptxgenjs');
const path = require('path');
const IMG = process.argv[2] || path.join(__dirname, 'assets');          // folder with the screenshots / renders
const OUT = process.argv[3] || 'Unfinished_pitch.pptx';
const im = f => path.join(IMG, f);

const C = { bg: '120D0B', card: '1B1411', ink: 'F4ECE8', line: '33261F', mut: 'B9AAA3', dim: '7D6E67', v: 'FF5A2E', vs: '3A1A10' };
const HEAD = 'Avenir Next Condensed Heavy';
const BODY = 'Avenir Next';
const BODYM = 'Avenir Next Medium';

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';          // 13.333 x 7.5 in
pres.title = 'Unfinished';
pres.theme = { headFontFace: HEAD, bodyFontFace: BODY };

const W = 13.333, H = 7.5, MX = 0.75;

function base(notes, page) {
  const s = pres.addSlide();
  s.background = { color: C.bg };
  if (page) {
    s.addText('UNFINISHED', { x: MX, y: 6.95, w: 3, h: 0.3, fontFace: HEAD, fontSize: 11, color: C.dim, charSpacing: 3, margin: 0, isTextBox: true });
    s.addText(String(page).padStart(2, '0'), { x: W - MX - 1, y: 6.95, w: 1, h: 0.3, fontFace: HEAD, fontSize: 11, color: C.dim, align: 'right', margin: 0, isTextBox: true });
  }
  s.addNotes(notes);
  return s;
}
const T = (s, text, o) => s.addText(text, Object.assign({ margin: 0, isTextBox: true, fontFace: BODY, color: C.ink, valign: 'top' }, o));
const label = (s, text, x, y, w, color) => T(s, text, { x, y, w: w || 8, h: 0.35, fontFace: HEAD, fontSize: 14, color: color || C.v, charSpacing: 2.5 });
const title = (s, text, o) => T(s, text, Object.assign({ x: MX, y: 1.05, w: 11.8, h: 1.0, fontFace: HEAD, fontSize: 44 }, o));

// ── 1 Cover ────────────────────────────────────────────────────────────────
let s = base(
  "Hi, we're [team]. In 2025 NIH cut thousands of research grants. It was front-page news, and then the news moved on. " +
  "Unfinished goes back for the research that was left behind.", 0);
s.addImage({ path: im('shot_map_r.png'), x: 7.25, y: 0.75, w: 5.6, h: 5.6 * 1178 / 1212, transparency: 0, altText: 'Spatial map of a human right atrium: orange spots are macrophage-rich, white dots mark NLRP3' });
label(s, 'BLIND SPOT HACKATHON 2026  ·  AFTER THE HEADLINES', MX, 0.75, 9, C.mut);
T(s, 'Unfinished', { x: MX, y: 2.15, w: 6.4, h: 1.5, fontFace: HEAD, fontSize: 90 });
T(s, [
  { text: 'We pick up heart research NIH cut in 2025 ', options: {} },
  { text: 'and finish what public data can.', options: { color: C.v } },
], { x: MX, y: 3.75, w: 5.6, h: 1.3, fontSize: 26, fontFace: BODYM });
T(s, '[Team name]', { x: MX, y: 6.2, w: 5, h: 0.4, fontSize: 16, color: C.mut });

// ── 2 Hook ─────────────────────────────────────────────────────────────────
s = base(
  "Last spring NIH froze or terminated 5,590 grants. Every dot here is one of them. For a few weeks it was everywhere. " +
  "Then the headlines moved on, and most people assume it all got sorted out.", 2);
s.addImage({ path: im('dots_all.png'), x: 6.6, y: 1.25, w: 6.0, h: 6.0 * 0.756 });
label(s, '2025', MX, 1.3);
T(s, 'NIH froze or cut 5,590 research grants.', { x: MX, y: 1.8, w: 5.6, h: 2.3, fontFace: HEAD, fontSize: 48 });
T(s, 'Then the headlines moved on.', { x: MX, y: 4.3, w: 5.6, h: 1.6, fontFace: HEAD, fontSize: 48, color: C.v });

// ── 3 The blind spot ───────────────────────────────────────────────────────
s = base(
  "It didn't. 383 of those grants were about the heart. Most were quietly reinstated. These 43 never came back. " +
  "Nobody tracks what questions they were asking. We read all 43, and asked which ones public data can still answer. Three can.", 3);
s.addImage({ path: im('dots_43.png'), x: 6.6, y: 1.25, w: 6.0, h: 6.0 * 0.756 });
T(s, '43', { x: MX, y: 0.95, w: 5, h: 2.2, fontFace: HEAD, fontSize: 160, color: C.v });
T(s, 'heart grants never came back.', { x: MX, y: 3.25, w: 5.6, h: 1.4, fontFace: HEAD, fontSize: 40 });
const funnel = [['383', 'heart grants cut'], ['89%', 'quietly reinstated'], ['3', 'testable today with public data']];
funnel.forEach(([n, t], i) => {
  T(s, n, { x: MX + i * 1.9, y: 4.95, w: 1.8, h: 0.6, fontFace: HEAD, fontSize: 30, color: C.ink });
  T(s, t, { x: MX + i * 1.9, y: 5.55, w: 1.7, h: 0.7, fontSize: 13, color: C.mut });
});

// ── 4 Introducing ──────────────────────────────────────────────────────────
s = base(
  "So we built Unfinished. It finds every cut heart grant, reads what each one was trying to answer, decides whether public data " +
  "can finish it, and then does that work in the open and hands it back to the people who started it. This is the live site.", 4);
label(s, 'INTRODUCING', MX, 0.8);
T(s, 'Unfinished', { x: MX, y: 1.15, w: 4.4, h: 1.0, fontFace: HEAD, fontSize: 54 });
const steps = [['Find', 'Every NIH heart grant that is still cut, checked against RePORTER.'],
               ['Judge', 'Read each aim. Can public data answer it today?'],
               ['Finish', 'Run the analysis on public human data, per person.'],
               ['Hand back', 'Results, code and a next experiment, back to the team.']];
steps.forEach(([h, t], i) => {
  const y = 2.45 + i * 1.08;
  s.addShape(pres.shapes.OVAL, { x: MX, y: y + 0.02, w: 0.42, h: 0.42, fill: { color: C.v }, line: { color: C.v } });
  T(s, String(i + 1), { x: MX, y: y + 0.02, w: 0.42, h: 0.42, fontFace: HEAD, fontSize: 16, color: C.bg, align: 'center', valign: 'middle' });
  T(s, h, { x: MX + 0.62, y: y - 0.02, w: 3.6, h: 0.4, fontFace: HEAD, fontSize: 22 });
  T(s, t, { x: MX + 0.62, y: y + 0.38, w: 3.7, h: 0.6, fontSize: 13, color: C.mut });
});
// browser frame around the real product screenshot
const bx = 5.55, by = 1.0, bw = 7.05, bh = 0.36, ih = bw * 1498 / 2880;
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: bx, y: by, w: bw, h: bh + ih + 0.04, rectRadius: 0.08, fill: { color: C.card }, line: { color: C.line, width: 1 },
  shadow: { type: 'outer', color: '000000', opacity: 0.55, blur: 18, offset: 6, angle: 90 } });
['FF5F57', 'FEBC2E', '28C840'].forEach((c, i) => s.addShape(pres.shapes.OVAL, { x: bx + 0.16 + i * 0.2, y: by + 0.12, w: 0.12, h: 0.12, fill: { color: c }, line: { color: c } }));
T(s, 'random-guy-05.github.io/unfinished', { x: bx + 1.0, y: by + 0.07, w: 5, h: 0.24, fontSize: 10, color: C.mut, valign: 'middle' });
s.addImage({ path: im('shot_hero.png'), x: bx + 0.02, y: by + bh, w: bw - 0.04, h: ih - 0.02, altText: 'Screenshot of the Unfinished live page' });
T(s, 'Live now. Every cut heart grant gets a verdict and a reason, so the pick is auditable.', { x: bx, y: by + bh + ih + 0.3, w: bw, h: 0.6, fontSize: 14, color: C.mut });

// ── 5 Case 01 ──────────────────────────────────────────────────────────────
s = base(
  "Here's the first one we picked up. A UC Davis fellowship on what starts atrial fibrillation, the most common heart rhythm disorder. " +
  "Terminated last August with money still in it. Its whole premise: an inflammation sensor called NLRP3 switches on inside heart-muscle cells " +
  "and kicks off AF. That premise came from a 2018 Circulation paper. And it's testable with public data.", 5);
label(s, 'CASE 01  ·  F31HL168956  ·  UC DAVIS', MX, 0.8);
title(s, 'What starts atrial fibrillation?', { fontSize: 54, h: 1.1 });
s.addShape(pres.shapes.RECTANGLE, { x: MX, y: 2.55, w: 11.83, h: 2.3, fill: { color: C.card }, line: { color: C.line, width: 1 } });
T(s, 'THE GRANT’S PREMISE', { x: MX + 0.45, y: 2.85, w: 6, h: 0.3, fontFace: HEAD, fontSize: 13, color: C.mut, charSpacing: 2.5 });
T(s, [
  { text: 'An inflammation sensor, NLRP3, switches on ', options: {} },
  { text: 'inside heart-muscle cells', options: { color: C.v } },
  { text: ' and starts AF.', options: {} },
], { x: MX + 0.45, y: 3.25, w: 10.9, h: 1.4, fontFace: HEAD, fontSize: 36 });
const facts = [['Aug 28, 2025', 'terminated by NIH'], ['$15k of $94k', 'left unspent'], ['Circulation 2018', 'the paper it was built on']];
facts.forEach(([n, t], i) => {
  T(s, n, { x: MX + i * 4.0, y: 5.25, w: 3.8, h: 0.6, fontFace: HEAD, fontSize: 30 });
  T(s, t, { x: MX + i * 4.0, y: 5.85, w: 3.8, h: 0.4, fontSize: 14, color: C.mut });
});

// ── 6 Data ─────────────────────────────────────────────────────────────────
s = base(
  "We tested that premise in 147 people: four public single-cell atlases of human atria, including one that compares people with and " +
  "without AF, plus 14 tissue sections where you can see where cells sit. Everything is tested per person, not per cell.", 6);
T(s, '147', { x: MX, y: 0.75, w: 5, h: 2.3, fontFace: HEAD, fontSize: 170, color: C.v });
T(s, 'human hearts. All public data.', { x: MX, y: 3.05, w: 11.8, h: 0.8, fontFace: HEAD, fontSize: 40 });
T(s, '835,551 nuclei and cells  ·  27,259 tissue spots  ·  every test run per person', { x: MX, y: 3.85, w: 11, h: 0.4, fontSize: 16, color: C.mut });
const ds = [['34', 'Left atria, AF vs no AF', 'Ellinor lab 2024'], ['47', 'Right atria', 'CAREBANK cohort'], ['54', 'Right atria', 'PERIHEART cohort'],
            ['12', 'Left atria, AF vs no AF', 'Hulsmans, Science 2023'], ['14', 'Tissue sections', 'Heart Cell Atlas + GSE331446']];
const dw = (W - 2 * MX - 4 * 0.2) / 5;
ds.forEach(([n, a, b], i) => {
  const x = MX + i * (dw + 0.2);
  s.addShape(pres.shapes.RECTANGLE, { x, y: 4.7, w: dw, h: 1.85, fill: { color: C.card }, line: { color: C.line, width: 1 } });
  T(s, n, { x: x + 0.25, y: 4.9, w: dw - 0.4, h: 0.6, fontFace: HEAD, fontSize: 32, color: i === 4 ? C.v : C.ink });
  T(s, a, { x: x + 0.25, y: 5.5, w: dw - 0.4, h: 0.5, fontSize: 13, fontFace: BODYM });
  T(s, b, { x: x + 0.25, y: 5.95, w: dw - 0.4, h: 0.5, fontSize: 12, color: C.mut });
});

// chart helpers
const axisTxt = { catAxisLabelColor: C.mut, valAxisLabelColor: C.mut, catAxisLabelFontFace: BODY, valAxisLabelFontFace: BODY };

// ── 7 Result 1 ─────────────────────────────────────────────────────────────
s = base(
  "First question: who actually makes NLRP3? We added up every NLRP3 transcript and asked which cells it came from. " +
  "In all three big atlases, 62 to 78 percent comes from macrophages, the heart's immune cells. Heart muscle: 4 to 8 percent.", 7);
label(s, 'FINDING 1', MX, 0.8);
title(s, 'The sensor isn’t in heart muscle.', { fontSize: 48 });
s.addChart(pres.charts.BAR, [
  { name: 'Macrophages', labels: ['Ellinor · 34 people', 'CAREBANK · 47', 'PERIHEART · 54'], values: [62.3, 78.1, 65.5] },
  { name: 'Heart muscle', labels: ['Ellinor · 34 people', 'CAREBANK · 47', 'PERIHEART · 54'], values: [6.3, 3.6, 8.1] },
  { name: 'Fibroblasts', labels: ['Ellinor · 34 people', 'CAREBANK · 47', 'PERIHEART · 54'], values: [13.4, 5.3, 6.5] },
  { name: 'Other cells', labels: ['Ellinor · 34 people', 'CAREBANK · 47', 'PERIHEART · 54'], values: [18.0, 13.0, 19.9] },
], Object.assign({
  x: MX, y: 2.35, w: 7.9, h: 4.3, barDir: 'bar', barGrouping: 'percentStacked', barGapWidthPct: 55,
  chartColors: [C.v, C.ink, '6E5D55', '3A2C26'], catAxisOrientation: 'maxMin',
  showLegend: true, legendPos: 't', legendFontSize: 13, legendColor: C.mut, legendFontFace: BODY,
  catAxisLabelFontSize: 14, valAxisHidden: true, valGridLine: { style: 'none' }, catGridLine: { style: 'none' }, catAxisLineShow: false,
  showValue: false,
}, axisTxt));
T(s, '62–78%', { x: 9.05, y: 2.55, w: 3.6, h: 1.1, fontFace: HEAD, fontSize: 66, color: C.v });
T(s, 'of NLRP3 RNA is made by macrophages', { x: 9.05, y: 3.65, w: 3.4, h: 0.7, fontSize: 16 });
T(s, '4–8%', { x: 9.05, y: 4.55, w: 3.6, h: 1.1, fontFace: HEAD, fontSize: 66 });
T(s, 'by heart muscle', { x: 9.05, y: 5.65, w: 3.4, h: 0.5, fontSize: 16 });

// ── 8 Result 2 ─────────────────────────────────────────────────────────────
s = base(
  "But some NLRP3 does show up in heart-muscle cells. Is it real? When you break tissue up for sequencing, loose RNA sticks to everything. " +
  "We measured that leakage in each person. NLRP3 in heart muscle sits right on the leakage line. And the test isn't blind: genes heart muscle " +
  "really makes, like GSDMD, clear it by up to 38 times. And none of this changes with AF: zero of 32 tests.", 8);
label(s, 'FINDING 2', MX, 0.8);
title(s, 'What’s there is leakage.', { fontSize: 48 });
s.addChart(pres.charts.BAR, [
  { name: 'Ellinor', labels: ['NLRP3', 'IL1B', 'CASP1', 'PYCARD', 'IL18', 'GSDMD'], values: [0.7, 1.4, 1.2, 1.9, 2.2, 2.5] },
  { name: 'CAREBANK', labels: ['NLRP3', 'IL1B', 'CASP1', 'PYCARD', 'IL18', 'GSDMD'], values: [0.9, 1.0, 3.8, 12.0, 5.9, 37.6] },
  { name: 'PERIHEART', labels: ['NLRP3', 'IL1B', 'CASP1', 'PYCARD', 'IL18', 'GSDMD'], values: [0.9, 1.0, 5.0, 9.3, 4.8, 27.7] },
], Object.assign({
  x: MX, y: 2.35, w: 7.9, h: 4.35, barDir: 'bar', barGapWidthPct: 45, catAxisOrientation: 'maxMin',
  chartColors: [C.ink, 'A8968D', '5E4E47'], showLegend: true, legendPos: 't', legendFontSize: 13, legendColor: C.mut, legendFontFace: BODY,
  catAxisLabelFontSize: 15, valAxisLabelFontSize: 12, valAxisLogScaleBase: 10, valAxisMinVal: 0.1, valAxisMaxVal: 100,
  catAxisCrossesAt: 1, valAxisLabelFormatCode: 'General"×"', catAxisLabelPos: 'low',
  valGridLine: { color: '33261F', size: 0.75 }, catGridLine: { style: 'none' },
  catAxisLineShow: true, catAxisLineColor: C.v, catAxisLineSize: 2.5, valAxisLineShow: false,
}, axisTxt));
T(s, '1× line = each person’s leakage', { x: 9.05, y: 2.45, w: 3.6, h: 0.4, fontFace: HEAD, fontSize: 17, color: C.v });
T(s, 'NLRP3', { x: 9.05, y: 3.1, w: 3.6, h: 0.4, fontFace: HEAD, fontSize: 18, color: C.mut });
T(s, '0.7–0.9×', { x: 9.05, y: 3.45, w: 3.6, h: 0.8, fontFace: HEAD, fontSize: 48 });
T(s, 'GSDMD (positive control)', { x: 9.05, y: 4.35, w: 3.6, h: 0.4, fontFace: HEAD, fontSize: 18, color: C.mut });
T(s, 'up to 38×', { x: 9.05, y: 4.7, w: 3.6, h: 0.8, fontFace: HEAD, fontSize: 48 });
s.addShape(pres.shapes.RECTANGLE, { x: 9.05, y: 5.75, w: 3.55, h: 0.85, fill: { color: C.vs }, line: { color: C.vs } });
T(s, [{ text: '0 of 32 ', options: { fontFace: HEAD, color: C.v, fontSize: 22 } }, { text: 'tests change with AF', options: { fontSize: 14 } }],
  { x: 9.25, y: 5.75, w: 3.3, h: 0.85, valign: 'middle' });

// ── 9 Tissue ───────────────────────────────────────────────────────────────
s = base(
  "Single-cell data lose where cells sit, so we checked real tissue. Orange is macrophage content; white dots are where NLRP3 was detected. " +
  "The white follows the orange in all 8 sections we could test, never the heart muscle. In scarred atria it also clusters in fibrotic " +
  "patches: a lead, not a result.", 9);
label(s, 'FINDING 3', MX, 0.8);
title(s, 'In real tissue, it follows macrophages.', { fontSize: 44 });
s.addImage({ path: im('shot_map_h.png'), x: MX, y: 2.2, w: 5.6, h: 5.6 * 948 / 1212, altText: 'Healthy right atrium spatial map' });
s.addImage({ path: im('shot_map_r.png'), x: 6.55, y: 2.15, w: 4.2, h: 4.2 * 1178 / 1212, altText: 'Remodeled right atrium spatial map' });
T(s, '8 of 8', { x: 11.05, y: 2.3, w: 1.6, h: 0.8, fontFace: HEAD, fontSize: 40, color: C.v });
T(s, 'sections. Never heart muscle.', { x: 11.05, y: 3.1, w: 1.6, h: 1.1, fontSize: 14 });
T(s, 'Orange = macrophages\nWhite dot = NLRP3', { x: 11.05, y: 4.6, w: 1.6, h: 0.9, fontSize: 12, color: C.mut });
T(s, 'Healthy atrium', { x: MX, y: 6.6, w: 4, h: 0.3, fontSize: 12, color: C.mut });
T(s, 'Scarred atrium', { x: 6.55, y: 6.6, w: 4, h: 0.3, fontSize: 12, color: C.mut });

// ── 10 Punchline ───────────────────────────────────────────────────────────
s = base(
  "And here's the part that matters for the grant. Its lab-grown atrial tissue was built from heart-muscle cells and fibroblasts. " +
  "No macrophages. The cell that makes NLRP3 was missing from the experiment built to test it. The idea isn't dead. It's missing a cell.", 10);
T(s, [
  { text: 'The grant’s lab-grown heart tissue had ', options: {} },
  { text: 'no macrophages.', options: { color: C.v } },
], { x: MX, y: 1.35, w: 11.5, h: 3.2, fontFace: HEAD, fontSize: 64 });
T(s, 'The cell that makes NLRP3 was missing from the experiment built to test it.', { x: MX, y: 5.0, w: 10, h: 0.9, fontSize: 22, color: C.mut });

// ── 11 Hand it back ────────────────────────────────────────────────────────
s = base(
  "So we hand it back, with credit. The fellow gets a concrete next experiment. Any lab with atrial tissue can settle the protein question " +
  "with one staining run. And there are 42 more cut heart grants on the site, each with a verdict. To be clear about limits: this is RNA, " +
  "no atlas records blood pressure, and these are long-standing AF cases.", 11);
label(s, 'WHAT HAPPENS NEXT', MX, 0.8);
title(s, 'We hand it back.', { fontSize: 48 });
const cards = [['To the fellow', 'Add macrophages to the tissue model. Heart–macrophage assembloids already exist.', 'Cell Stem Cell, 2025'],
               ['To any heart lab', 'Stain for NLRP3 and ASC specks with macrophage and muscle markers. Settles RNA vs protein.', 'One staining run'],
               ['To the next team', '42 more cut heart grants are on the site, each with a verdict and a reason.', 'random-guy-05.github.io/unfinished']];
const cw = (W - 2 * MX - 2 * 0.3) / 3;
cards.forEach(([h, t, f], i) => {
  const x = MX + i * (cw + 0.3);
  s.addShape(pres.shapes.RECTANGLE, { x, y: 2.35, w: cw, h: 3.4, fill: { color: C.card }, line: { color: C.line, width: 1 } });
  T(s, String(i + 1).padStart(2, '0'), { x: x + 0.35, y: 2.6, w: 1, h: 0.6, fontFace: HEAD, fontSize: 30, color: C.v });
  T(s, h, { x: x + 0.35, y: 3.25, w: cw - 0.7, h: 0.5, fontFace: HEAD, fontSize: 22 });
  T(s, t, { x: x + 0.35, y: 3.8, w: cw - 0.7, h: 1.3, fontSize: 15, color: C.ink });
  T(s, f, { x: x + 0.35, y: 5.2, w: cw - 0.7, h: 0.35, fontSize: 12, color: C.mut });
});
T(s, 'Limits, said plainly: this is RNA, not protein. No atlas records blood pressure. These are long-standing AF cases.',
  { x: MX, y: 6.05, w: 11.8, h: 0.4, fontSize: 13, color: C.mut });

// ── 12 Close ───────────────────────────────────────────────────────────────
s = base(
  "Every cut grant is a question someone already paid to ask. The news moved on; the questions didn't. Scan the code to try it. Thank you.", 0);
T(s, [
  { text: 'Every cut grant is a question someone already paid to ask. ', options: {} },
  { text: 'We’re finishing them.', options: { color: C.v } },
], { x: MX, y: 1.3, w: 7.6, h: 3.2, fontFace: HEAD, fontSize: 54 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 9.35, y: 1.45, w: 3.2, h: 3.2, rectRadius: 0.12, fill: { color: C.card }, line: { color: C.line, width: 1 } });
s.addImage({ path: im('qr.png'), x: 9.6, y: 1.7, w: 2.7, h: 2.7, altText: 'QR code linking to the live site' });
T(s, 'Scan to try it', { x: 9.35, y: 4.8, w: 3.2, h: 0.4, fontSize: 14, color: C.mut, align: 'center' });
T(s, [
  { text: 'random-guy-05.github.io/unfinished', options: { breakLine: true, hyperlink: { url: 'https://random-guy-05.github.io/unfinished/' } } },
  { text: 'github.com/random-guy-05/unfinished', options: { hyperlink: { url: 'https://github.com/random-guy-05/unfinished' } } },
], { x: MX, y: 5.2, w: 7, h: 0.8, fontSize: 18, fontFace: BODYM, color: C.ink, paraSpaceAfter: 4 });
T(s, '[Team name]  ·  [contact]', { x: MX, y: 6.3, w: 7, h: 0.4, fontSize: 16, color: C.mut });

pres.writeFile({ fileName: OUT }).then(f => console.log('saved', f));
