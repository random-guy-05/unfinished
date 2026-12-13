"""Fill Microsoft's built-in 'Editorial' PowerPoint template with the Unfinished pitch.

Usage: python pitch/thmx2pptx.py "/Applications/Microsoft PowerPoint.app/Contents/Resources/Office Themes/Editorial-new.thmx" pitch/Editorial-new.pptx
       python pitch/build_deck.py . pitch/Unfinished_pitch.pptx
"""
import re, sys, copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from lxml import etree

W = sys.argv[1]
OUT = sys.argv[2]
IMG = W + '/pitch/img/'

INK = RGBColor(0x17, 0x17, 0x17)
RED = RGBColor(0xC8, 0x35, 0x0F)
STONE = RGBColor(0x8F, 0x86, 0x76)
SAND = RGBColor(0xC9, 0xBF, 0xAE)
PAPER = RGBColor(0xE4, 0xDF, 0xD4)
MUTED = RGBColor(0x59, 0x55, 0x4E)

import os
# Editorial-new.pptx = PowerPoint's built-in 'Editorial' theme, converted with thmx2pptx.py
p = Presentation(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Editorial-new.pptx'))

# drop the "Classified as Microsoft Confidential" label that ships on the master
m = p.slide_master
for sp in list(m.shapes):
    if sp.has_text_frame and 'Confidential' in sp.text_frame.text:
        sp._element.getparent().remove(sp._element)

L = {l.name.strip(): l for l in p.slide_layouts}


def slide(layout, notes):
    s = p.slides.add_slide(L[layout])
    s.notes_slide.notes_text_frame.text = notes
    return s


def ph(s, idx):
    for x in s.placeholders:
        if x.placeholder_format.idx == idx:
            return x
    raise KeyError(idx)


def fill(shape, paras, size=None, bold_first=False):
    """paras: list of str or (str, dict). Keeps placeholder styling; one <a:p> per item."""
    tf = shape.text_frame
    tf.text = ''
    for i, item in enumerate(paras):
        text, opt = (item, {}) if isinstance(item, str) else item
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = para.add_run()
        r.text = text
        if opt.get('size') or size:
            r.font.size = Pt(opt.get('size') or size)
        if opt.get('bold'):
            r.font.bold = True
        if opt.get('color') is not None:
            r.font.color.rgb = opt['color']
        if opt.get('level'):
            para.level = opt['level']
        if opt.get('nobullet'):
            pPr = para._p.get_or_add_pPr()
            pPr.set('marL', '0'); pPr.set('indent', '0')
            etree.SubElement(pPr, '{http://schemas.openxmlformats.org/drawingml/2006/main}buNone')
        if opt.get('space_before') is not None:
            para.space_before = Pt(opt['space_before'])
    return tf


def drop(shape):
    shape._element.getparent().remove(shape._element)


def textbox(s, x, y, w, h, paras, size=14, color=MUTED, name=None):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tb.text_frame.word_wrap = True
    for attr in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'):
        setattr(tb.text_frame, attr, 0)
    for i, item in enumerate(paras):
        text, opt = (item, {}) if isinstance(item, str) else item
        para = tb.text_frame.paragraphs[0] if i == 0 else tb.text_frame.add_paragraph()
        r = para.add_run(); r.text = text
        r.font.size = Pt(opt.get('size', size)); r.font.color.rgb = opt.get('color', color)
        if opt.get('bold'): r.font.bold = True
        if opt.get('space_before') is not None: para.space_before = Pt(opt['space_before'])
    if name: tb.name = name
    return tb


def style_chart_text(chart, size=12):
    chart.font.size = Pt(size)
    chart.font.name = '+mn-lt'
    chart.font.color.rgb = MUTED


# 1 ── Cover ───────────────────────────────────────────────────────────────
s = slide('Title', (
    "Hi, we're [team]. The theme is after the headlines. In 2025 the NIH grant cuts were front-page news "
    "for a few weeks, then the news moved on. Some of that research never restarted. Unfinished picks one of "
    "those grants back up and does the part public data can do. Today: one heart grant, and what 147 human "
    "atria say about the idea it was built on."))
fill(ph(s, 0), ['Unfinished'])
fill(ph(s, 1), ['Picking up a heart grant NIH cut in 2025  ·  [Team name]'])

# 2 ── 43 ─────────────────────────────────────────────────────────────────
s = slide('Number Large', (
    "NIH froze or terminated about 5,600 grants in 2025. 383 were about the heart. Most of those quietly came "
    "back, 89 percent. 43 are still cut. We read all 43 abstracts and asked one question: which have an aim "
    "public data can test today? Three did. We took one."))
fill(ph(s, 1), ['43'])
fill(ph(s, 0), [
    'heart grants NIH cut in 2025 are still cut',
    ('383 heart grants were cut. Most came back. We read the 43 that didn’t and found 3 that public data can test.',
     {'size': 16, 'space_before': 18}),
])

# 3 ── The grant ──────────────────────────────────────────────────────────
s = slide('Content 3', (
    "Atrial fibrillation is the most common rhythm problem and high blood pressure is its biggest driver. "
    "This fellowship asked how. Its starting point was a 2018 Circulation paper that put NLRP3, an inflammation "
    "sensor, inside atrial heart-muscle cells. The fellowship was terminated in August 2025 with money left. "
    "That starting point is something public data can check."))
fill(ph(s, 0), ['The grant we picked up'])
fill(ph(s, 1), [
    ('F31HL168956', {'bold': True, 'nobullet': True, 'size': 24}),
    ('NHLBI fellowship, UC Davis. Terminated August 28, 2025 with $15k of $94k unspent.', {'nobullet': True, 'space_before': 4}),
    ('The question', {'bold': True, 'nobullet': True, 'size': 24, 'space_before': 28}),
    ('Does pressure on the atrium switch on the NLRP3 inflammasome inside heart-muscle cells, scar the tissue, and start atrial fibrillation?',
     {'nobullet': True, 'space_before': 4}),
    ('Built on', {'bold': True, 'nobullet': True, 'size': 24, 'space_before': 28}),
    ('Yao et al., Circulation 2018, which reported NLRP3 in atrial heart muscle.', {'nobullet': True, 'space_before': 4}),
])

# 4 ── Data ───────────────────────────────────────────────────────────────
s = slide('Title Only', (
    "Four single-cell atlases, 147 people, about 836,000 nuclei and cells, including one atlas that compares "
    "people with and without AF. Then 14 tissue sections where we can see where cells sit. All public. "
    "Every test is done per person, not per cell."))
fill(ph(s, 0), ['What we tested it with'])
rows = [('Dataset', 'Atria', 'People', 'Nuclei / cells'),
        ('Ellinor lab, 2024 (GSE255612)', 'Left, AF and no AF', '34', '179,697'),
        ('CAREBANK cohort', 'Right', '47', '221,756'),
        ('PERIHEART cohort', 'Right', '54', '392,819'),
        ('Hulsmans et al., 2023', 'Left, AF and no AF', '12', '41,279'),
        ('Total', '', '147', '835,551')]
tbl = s.shapes.add_table(len(rows), 4, Inches(0.35), Inches(2.1), Inches(12.31), Inches(3.3)).table
for c, wdt in enumerate([5.0, 3.3, 1.6, 2.41]):
    tbl.columns[c].width = Inches(wdt)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.text = val
        para = cell.text_frame.paragraphs[0]
        para.alignment = PP_ALIGN.RIGHT if c >= 2 else PP_ALIGN.LEFT
        run = para.runs[0] if para.runs else para.add_run()
        run.font.size = Pt(18)
        run.font.bold = r in (0, len(rows) - 1)
        run.font.color.rgb = INK
        cell.fill.background()
        cell.margin_left = cell.margin_right = Inches(0.08)
# plain table: no banding, no theme style fill
tblPr = tbl._tbl.tblPr
tblPr.set('firstRow', '0'); tblPr.set('bandRow', '0')
textbox(s, 0.35, 5.75, 12.3, 0.8, [
    'Plus 14 tissue sections (Visium, 27,259 spots): 8 healthy atria, 6 with fibro-fatty remodeling.',
    ('Sources: GEO; CZ CELLxGENE; Heart Cell Atlas (Kanemaru et al., Nature 2023); GSE331446', {'size': 12, 'space_before': 6}),
], size=16)

# 5 ── Who makes NLRP3 ────────────────────────────────────────────────────
s = slide('Title Only', (
    "First question: who makes NLRP3? We added up every NLRP3 transcript and asked which cells it came from. "
    "In all three nucleus atlases, 62 to 78 percent comes from macrophages, the heart's resident immune cells. "
    "Heart muscle adds 4 to 8 percent."))
fill(ph(s, 0), ['Who actually makes NLRP3?'])
cd = CategoryChartData()
cd.categories = ['Left atria · Ellinor · 34 people', 'Right atria · CAREBANK · 47', 'Right atria · PERIHEART · 54']
cd.add_series('Macrophages', (62.3, 78.1, 65.5))
cd.add_series('Heart muscle', (6.3, 3.6, 8.1))
cd.add_series('Fibroblasts', (13.4, 5.3, 6.5))
cd.add_series('Everything else', (18.0, 13.0, 19.9))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_STACKED_100, Inches(0.35), Inches(2.0), Inches(8.6), Inches(4.6), cd)
ch = gf.chart
style_chart_text(ch, 14)
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False
ch.legend.font.size = Pt(14)
for ser, col in zip(ch.series, [RED, INK, STONE, PAPER]):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col
    ser.format.line.fill.background()
plot = ch.plots[0]; plot.gap_width = 45; plot.overlap = 100
ser = ch.series[0]
ser.data_labels.show_value = True; ser.data_labels.number_format = '0"%"'; ser.data_labels.number_format_is_linked = False
ser.data_labels.font.size = Pt(16); ser.data_labels.font.bold = True; ser.data_labels.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
ser.data_labels.position = XL_LABEL_POSITION.INSIDE_BASE
va = ch.value_axis; va.visible = False; va.has_major_gridlines = False
ca = ch.category_axis; ca.reverse_order = True; ca.format.line.fill.background()
ca.tick_labels.font.size = Pt(14)
textbox(s, 9.45, 2.35, 3.2, 4.2, [
    ('62–78%', {'size': 54, 'bold': True, 'color': RED}),
    ('of the NLRP3 RNA in the atrium comes from macrophages.', {'size': 16, 'color': INK}),
    ('4–8%', {'size': 54, 'bold': True, 'color': INK, 'space_before': 18}),
    ('comes from heart muscle.', {'size': 16, 'color': INK}),
], name='Callout')

# 6 ── Leakage ────────────────────────────────────────────────────────────
s = slide('Title Only', (
    "Some NLRP3 does show up in heart-muscle nuclei. Is it real? When tissue is broken up for single-nucleus "
    "sequencing, loose RNA sticks to every nucleus. We measured that leakage in each person with six genes only "
    "immune cells make. NLRP3 in heart muscle sits right at the leakage line, 0.7 to 0.9 times. The test isn't "
    "blind: the back half of the pathway, the GSDMD pore and IL-18, clears the line by up to 38 times. Heart "
    "muscle has the machinery's back half, not the sensor."))
fill(ph(s, 0), ['Is the heart-muscle signal real?'])
genes = ['NLRP3', 'IL1B', 'CASP1', 'PYCARD', 'IL18', 'GSDMD']
vals = {'Ellinor': [0.7, 1.4, 1.2, 1.9, 2.2, 2.5],
        'CAREBANK': [0.9, 1.0, 3.8, 12.0, 5.9, 37.6],
        'PERIHEART': [0.9, 1.0, 5.0, 9.3, 4.8, 27.7]}
cd = CategoryChartData(); cd.categories = genes
for k, v in vals.items():
    cd.add_series(k, v)
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.35), Inches(2.0), Inches(8.6), Inches(4.9), cd)
ch = gf.chart; style_chart_text(ch, 14)
ch.has_legend = True; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(14)
for ser, col in zip(ch.series, [INK, STONE, SAND]):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = col; ser.format.line.fill.background()
    ser.invert_if_negative = False
# NLRP3 and IL1B bars in red: they sit on the leakage line
for ser, col in zip(ch.series, [RGBColor(0xC8, 0x35, 0x0F), RGBColor(0xDB, 0x6A, 0x4A), RGBColor(0xEB, 0xA2, 0x8B)]):
    for i in (0, 1):
        pt = ser.points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = col
        dPt = ser._element.findall('{http://schemas.openxmlformats.org/drawingml/2006/chart}dPt')[-1]
        inv = etree.Element('{http://schemas.openxmlformats.org/drawingml/2006/chart}invertIfNegative'); inv.set('val', '0')
        dPt.find('{http://schemas.openxmlformats.org/drawingml/2006/chart}idx').addnext(inv)
ch.plots[0].gap_width = 60; ch.plots[0].overlap = 0
ca = ch.category_axis; ca.reverse_order = True; ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
ca.tick_labels.font.size = Pt(16); ca.tick_labels.font.bold = True
ca.format.line.fill.solid(); ca.format.line.fill.fore_color.rgb = RED; ca.format.line.width = Pt(2)
va = ch.value_axis; va.has_major_gridlines = True
va.major_gridlines.format.line.fill.solid(); va.major_gridlines.format.line.fill.fore_color.rgb = PAPER
va.format.line.fill.background(); va.tick_labels.font.size = Pt(12)
va.number_format = 'General"×"'; va.number_format_is_linked = False
va.minimum_scale = 0.1; va.maximum_scale = 100
# log scale, bars grow out from 1× (the leakage line)
C = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'
valAx = ch._chartSpace.find('.//' + C + 'valAx')
scaling = valAx.find(C + 'scaling')
lb = etree.SubElement(scaling, C + 'logBase'); lb.set('val', '10'); scaling.remove(lb); scaling.insert(0, lb)
catAx = ch._chartSpace.find('.//' + C + 'catAx')
crosses = catAx.find(C + 'crosses')
if crosses is not None:
    crossesAt = etree.Element(C + 'crossesAt'); crossesAt.set('val', '1')
    crosses.addprevious(crossesAt); catAx.remove(crosses)
textbox(s, 9.45, 2.35, 3.2, 4.4, [
    ('Red line = 1×', {'size': 18, 'bold': True, 'color': RED}),
    ('the background leakage measured in each person from six immune-only genes.', {'size': 14}),
    ('NLRP3: 0.7–0.9×', {'size': 18, 'bold': True, 'color': INK, 'space_before': 20}),
    ('Right on the line. Leakage, not expression.', {'size': 14}),
    ('GSDMD: up to 38×', {'size': 18, 'bold': True, 'color': INK, 'space_before': 20}),
    ('The back half of the pathway is really made in heart muscle, so the test can tell the difference.', {'size': 14}),
], name='Callout')

# 7 ── AF vs no AF ────────────────────────────────────────────────────────
s = slide('Number Large', (
    "Second question: does any of it go up in AF? We compared 18 people with AF and 16 without: 8 genes in "
    "4 cell types. None of the 32 tests moved. Macrophage numbers go up a little, which fits published work "
    "showing more macrophages arrive in AF."))
fill(ph(s, 1), ['0/32'])
fill(ph(s, 0), [
    'inflammasome tests differ between people with and without AF',
    ('18 with AF, 16 without. 8 genes in 4 cell types. Smallest adjusted p = 0.65.', {'size': 16, 'space_before': 18}),
    ('Macrophages do rise a little: 13.1% vs 10.9% of nuclei.', {'size': 16, 'space_before': 10}),
])

# 8 ── Tissue ─────────────────────────────────────────────────────────────
s = slide('Comparison', (
    "Single-cell data lose where cells sit, so we checked tissue sections. Darker spots hold more macrophages; "
    "red dots are spots where NLRP3 was detected. The red follows the dark, in all 8 sections we could test, "
    "and never follows heart muscle. One lead we didn't expect: in remodeled atria, NLRP3 also clusters in "
    "scarred patches. That's a lead, not a result."))
fill(ph(s, 0), ['Same answer in tissue'])
fill(ph(s, 1), ['Healthy atrium  ·  80 of 1,302 spots'])
fill(ph(s, 3), ['Remodeled atrium  ·  201 of 3,317 spots'])
for idx, f, label in [(2, 'ed_map_healthy.png', '1,302 spots · 80 with NLRP3'), (4, 'ed_map_remodeled.png', '3,317 spots · 201 with NLRP3')]:
    box = ph(s, idx); x, y, w = box.left, box.top, box.width; drop(box)
    pic = s.shapes.add_picture(IMG + f, x, y + Inches(0.1), height=Inches(4.0))
    pic.name = label
textbox(s, 0.35, 6.85, 12.3, 0.4, [
    'Darker spot = more macrophages.  Red spot = NLRP3 detected.  In all 8 sections we could test, NLRP3 tracked macrophages, never heart muscle.'
], size=14, color=INK)

# 9 ── Statement ──────────────────────────────────────────────────────────
s = slide('Statement', (
    "Here's why this matters for the grant itself. Its engineered atrial tissue was built from heart-muscle "
    "cells and fibroblasts. It had no macrophages, the cell that actually makes NLRP3. That doesn't kill the "
    "idea that pressure drives AF through inflammation. It tells the next person what to add."))
fill(ph(s, 13), ['The grant’s lab-grown atrium had no macrophages.'])
textbox(s, 0.35, 6.1, 11, 0.5, [
    'Its tissue model: decellularized human atrium reseeded with stem-cell heart muscle and fibroblasts (NIH RePORTER abstract).'
], size=14, color=INK)

# 10 ── Honest limits ──────────────────────────────────────────────────────
s = slide('Comparison', (
    "To be straight about it: immunologists already know macrophages carry NLRP3, and myeloid NLRP3 has been "
    "tied to AF in mice. What's new is the direct test of this grant's premise across four cohorts with a "
    "positive control. What we can't show: protein, blood pressure, or early AF."))
fill(ph(s, 0), ['What’s new, and what isn’t'])
fill(ph(s, 1), ['New here'])
fill(ph(s, 3), ['Not shown'])
fill(ph(s, 2), [
    'Heart-muscle NLRP3 is at leakage level in 147 people, with a built-in positive control',
    'No inflammasome change in established AF',
    'Scarred patches as a place to look (a lead)',
])
fill(ph(s, 4), [
    'Protein or activation. This is all RNA.',
    'Blood pressure. No atlas records it.',
    'Early AF. These are long-standing cases.',
])
textbox(s, 0.35, 6.85, 12.3, 0.4, [
    'Already known: macrophages carry NLRP3; myeloid NLRP3 drives AF in mice (Circulation 2024); recruited macrophages drive AF (Science 2023).'
], size=12)

# 11 ── Next ──────────────────────────────────────────────────────────────
s = slide('Conclusion', (
    "Unfinished is about handing work back. The fellow gets a concrete next experiment. Any lab with atrial "
    "tissue can settle the protein question with one staining run. And we've already run the same pipeline on "
    "a second cut grant."))
fill(ph(s, 0), ['Handing it back'])
fill(ph(s, 1), [
    ('To the fellow: add macrophages to the tissue model. Heart–macrophage assembloids already exist (Cell Stem Cell, 2025).', {'size': 20}),
    ('To any lab with atrial tissue: stain for NLRP3 and ASC specks alongside macrophage and muscle markers. That settles RNA vs protein.', {'size': 20, 'space_before': 12}),
    ('To us: the next cut grant. We already ran a COVID-heart one; its signal was a tissue-handling artifact.', {'size': 20, 'space_before': 12}),
])

# 12 ── Thanks ────────────────────────────────────────────────────────────
s = slide('Conclusion 2', "Everything is public and rerunnable. The full analysis is at the link. Thank you.")
fill(ph(s, 0), ['Thank you'])
fill(ph(s, 1), [
    'Full analysis, code and per-person results:',
    ('random-guy-05.github.io/unfinished', {'bold': True}),
    ('[Team name]  ·  [contact]', {'space_before': 14}),
])
r = ph(s, 1).text_frame.paragraphs[1].runs[0]
r.hyperlink.address = 'https://random-guy-05.github.io/unfinished/'

p.core_properties.title = 'Unfinished'
p.save(OUT)
print('saved', OUT, len(p.slides))
