# -*- coding: utf-8 -*-
"""把 Markdown 转成 .docx（保留标题/表格/代码块/列表，中文字体正确）"""
import re, sys
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

CJK, LATIN, MONO = 'Microsoft YaHei', 'Arial', 'Consolas'


def style_run(run, size=10.5, bold=None, italic=None, mono=False, color=None):
    lat = MONO if mono else LATIN
    run.font.name = lat
    rPr = run._element.get_or_add_rPr()
    rf = rPr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rPr.append(rf)
    rf.set(qn('w:ascii'), lat); rf.set(qn('w:hAnsi'), lat); rf.set(qn('w:eastAsia'), CJK)
    run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if italic is not None: run.font.italic = italic
    if color: run.font.color.rgb = RGBColor.from_string(color)


def shade(paragraph, fill='F2F4F7'):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), fill)
    pPr.append(shd)


TOKEN = re.compile(r'(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))')

def add_inline(p, text, size=10.5, mono_all=False, bold_all=False):
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**') and len(part) > 4:
            style_run(p.add_run(part[2:-2]), size, bold=True, mono=mono_all)
        elif part.startswith('`') and part.endswith('`') and len(part) > 2:
            style_run(p.add_run(part[1:-1]), size - 0.5, mono=True, bold=bold_all)
        elif part.startswith('[') and '](' in part:
            style_run(p.add_run(part[1:part.index(']')]), size, bold=bold_all, mono=mono_all)
        else:
            style_run(p.add_run(part), size, bold=bold_all, mono=mono_all)


def new_doc():
    doc = Document()
    st = doc.styles['Normal']
    st.font.name = LATIN
    st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), CJK)
    for s in doc.sections:
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.top_margin = s.bottom_margin = Cm(2.2)
        s.left_margin = s.right_margin = Cm(2.4)
    return doc


def make_table(doc, rows):
    cols = len(rows[0])
    t = doc.add_table(rows=0, cols=cols)
    t.style = 'Table Grid'
    for i, cells in enumerate(rows):
        tr = t.add_row()
        for j, c in enumerate(cells):
            cell = tr.cells[j]
            cell.text = ''
            p = cell.paragraphs[0]
            add_inline(p, c, size=9.5, bold_all=(i == 0))
            if i == 0:
                shade(p, 'DCE9F7')
    doc.add_paragraph()


def convert(md_path, out_path):
    lines = open(md_path, encoding='utf-8').read().split('\n')
    doc = new_doc()
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()

        # 代码块
        if s.startswith('```'):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith('```'):
                buf.append(lines[i]); i += 1
            i += 1
            for cl in buf:
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.space_before = Pt(0)
                style_run(p.add_run(cl if cl else ' '), 9, mono=True)
                shade(p)
            doc.add_paragraph()
            continue

        # 表格
        if s.startswith('|') and s.endswith('|'):
            rows = []
            while i < n and lines[i].strip().startswith('|'):
                raw = lines[i].strip().strip('|')
                cells = [c.strip() for c in raw.split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', c or '-') for c in cells):
                    rows.append(cells)
                i += 1
            if rows:
                make_table(doc, rows)
            continue

        # 标题
        m = re.match(r'(#{1,4})\s+(.*)', s)
        if m:
            lvl = len(m.group(1))
            h = doc.add_heading(level=lvl)
            add_inline(h, m.group(2), size={1: 17, 2: 14, 3: 12, 4: 11}[lvl], bold_all=True)
            for r in h.runs:
                r.font.color.rgb = RGBColor.from_string('1F2937')
            continue

        # 分隔线
        if re.fullmatch(r'-{3,}|\*{3,}', s):
            doc.add_paragraph()
            i += 1
            continue

        # 引用
        if s.startswith('>'):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            add_inline(p, s.lstrip('> ').strip(), size=10)
            for r in p.runs:
                r.font.italic = True; r.font.color.rgb = RGBColor.from_string('475569')
            i += 1
            continue

        # 列表
        mb = re.match(r'([-*+])\s+(.*)', s)
        mn = re.match(r'(\d+)\.\s+(.*)', s)
        if mb:
            p = doc.add_paragraph(style='List Bullet')
            txt = mb.group(2)
            txt = re.sub(r'^\[[ xX]\]\s*', '', txt)
            add_inline(p, txt)
        elif mn:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.75)
            add_inline(p, f'{mn.group(1)}. {mn.group(2)}')
        elif s:
            p = doc.add_paragraph()
            add_inline(p, s)
        i += 1

    doc.save(out_path)
    print('SAVED:', out_path)


if __name__ == '__main__':
    convert(sys.argv[1], sys.argv[2])
