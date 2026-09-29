# -*- coding: utf-8 -*-
"""SIer 納品体裁の docx を python-docx で組み立てるための共通ライブラリ。

このPC固有の制約（過去実測）を織り込んでいる。
- OOXML の子要素順序を守らないと Word がページ分割／PDF 書き出しで異常終了する
  → insert_ordered() を必ず通す
- 和文フォントは w:rFonts の eastAsia を個別指定しないと游ゴシックにならない
- 目次は TOC フィールド + settings.xml の <w:updateFields w:val="true"/> が必要
"""
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Pt, Mm, RGBColor, Emu

# ---------------------------------------------------------------- 定数
JP_GOTHIC = "游ゴシック"
JP_MINCHO = "游明朝"
MONO = "Consolas"
MONO_JP = "ＭＳ ゴシック"

# A4 縦・左右 20mm のとき本文幅は 170mm = 9639 DXA
PAGE_WIDTH_DXA = 9639

C_ACCENT = "1F4E79"      # 濃紺（見出し・表ヘッダ）
C_ACCENT2 = "2E75B6"     # 中間紺
C_HEADBG = "D9E2F3"      # 表ヘッダ背景
C_BANDBG = "F2F5FB"      # 縞
C_CODEBG = "F4F4F4"      # コード背景
C_NOTEBG = "EAF3FB"      # 注記
C_WARNBG = "FDF0E6"      # 注意
C_GREYTX = "595959"

# OOXML 子要素順序（CT_* の sequence に合わせる）
ORDER = {
    "tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize",
              "tblStyleColBandSize", "tblW", "jc", "tblCellSpacing", "tblInd",
              "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook",
              "tblCaption", "tblDescription"],
    "tcPr": ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd",
             "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"],
    "trPr": ["cnfStyle", "divId", "gridBefore", "gridAfter", "wBefore", "wAfter",
             "cantSplit", "trHeight", "tblHeader", "tblCellSpacing", "jc", "hidden"],
    "pPr": ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr",
            "widowControl", "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs",
            "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct",
            "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
            "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents",
            "suppressOverlap", "jc", "textDirection", "textAlignment",
            "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr",
            "pPrChange"],
    "sectPr": ["footnotePr", "endnotePr", "type", "pgSz", "pgMar", "paperSrc",
               "pgBorders", "lnNumType", "pgNumType", "cols", "formProt", "vAlign",
               "noEndnote", "titlePg", "textDirection", "bidi", "rtlGutter",
               "docGrid", "printerSettings"],
    "rPr": ["rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps", "strike",
            "dstrike", "outline", "shadow", "emboss", "imprint", "noProof",
            "snapToGrid", "vanish", "webHidden", "color", "spacing", "w", "kern",
            "position", "sz", "szCs", "highlight", "u", "effect", "bdr", "shd",
            "fitText", "vertAlign", "rtl", "cs", "em", "lang", "eastAsianLayout",
            "specVanish", "oMath"],
}


def insert_ordered(parent, child, kind):
    """kind の順序表に従って child を parent の正しい位置へ挿入する。"""
    order = ORDER[kind]
    tag = child.tag.split("}")[-1]
    try:
        idx = order.index(tag)
    except ValueError:
        parent.append(child)
        return child
    for existing in parent:
        etag = existing.tag.split("}")[-1]
        try:
            eidx = order.index(etag)
        except ValueError:
            continue
        if eidx > idx:
            existing.addprevious(child)
            return child
    parent.append(child)
    return child


def el(name, **attrs):
    e = OxmlElement("w:" + name)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


# ---------------------------------------------------------------- フォント
def set_run_font(run, name=JP_GOTHIC, size=None, bold=None, color=None,
                 eastasia=None, italic=None):
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = el("rFonts")
        insert_ordered(rPr, rFonts, "rPr")
    ea = eastasia or name
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), ea)
    return run


def style_font(style, name=JP_GOTHIC, size=None, bold=None, color=None, eastasia=None):
    if size is not None:
        style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    if color is not None:
        style.font.color.rgb = RGBColor.from_string(color)
    style.font.name = name
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = el("rFonts")
        insert_ordered(rPr, rFonts, "rPr")
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:eastAsia"), eastasia or name)


# ---------------------------------------------------------------- 段落装飾
def p_shade(paragraph, fill):
    pPr = paragraph._p.get_or_add_pPr()
    insert_ordered(pPr, el("shd", val="clear", color="auto", fill=fill), "pPr")


def p_border(paragraph, edges=("left",), sz=24, color=C_ACCENT2, space=4):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = el("pBdr")
        insert_ordered(pPr, pBdr, "pPr")
    for e in edges:
        pBdr.append(el(e, val="single", sz=sz, space=space, color=color))


def p_outline(paragraph, level):
    """目次に出さない見出し用（level=9）などに使う。"""
    pPr = paragraph._p.get_or_add_pPr()
    insert_ordered(pPr, el("outlineLvl", val=str(level)), "pPr")


def p_spacing(paragraph, before=None, after=None, line=None):
    pf = paragraph.paragraph_format
    if before is not None:
        pf.space_before = Pt(before)
    if after is not None:
        pf.space_after = Pt(after)
    if line is not None:
        pf.line_spacing = line


# ---------------------------------------------------------------- 表
def _tbl_pr(table):
    return table._tbl.tblPr



def _set_tbl_width(table, dxa=PAGE_WIDTH_DXA):
    tblPr = _tbl_pr(table)
    w = tblPr.find(qn("w:tblW"))
    if w is None:
        w = el("tblW", w=str(dxa), type="dxa")
        insert_ordered(tblPr, w, "tblPr")
    else:
        w.set(qn("w:w"), str(dxa))
        w.set(qn("w:type"), "dxa")
    return w

def set_table_borders(table, sz=4, color="A6B4CC", inner_color="C6CFE0"):
    tblPr = _tbl_pr(table)
    b = tblPr.find(qn("w:tblBorders"))
    if b is None:
        b = el("tblBorders")
        insert_ordered(tblPr, b, "tblPr")
    for tag, c in (("top", color), ("left", color), ("bottom", color),
                   ("right", color), ("insideH", inner_color), ("insideV", inner_color)):
        b.append(el(tag, val="single", sz=sz, space=0, color=c))


def set_table_cell_margins(table, top=40, start=80, bottom=40, end=80):
    tblPr = _tbl_pr(table)
    m = tblPr.find(qn("w:tblCellMar"))
    if m is None:
        m = el("tblCellMar")
        insert_ordered(tblPr, m, "tblPr")
    for tag, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        e = el(tag, w=str(v), type="dxa")
        m.append(e)


def cell_shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    old = tcPr.find(qn("w:shd"))
    if old is not None:
        tcPr.remove(old)
    insert_ordered(tcPr, el("shd", val="clear", color="auto", fill=fill), "tcPr")


def cell_valign(cell, val="center"):
    tcPr = cell._tc.get_or_add_tcPr()
    insert_ordered(tcPr, el("vAlign", val=val), "tcPr")


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    insert_ordered(trPr, el("tblHeader"), "trPr")


def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    insert_ordered(trPr, el("cantSplit"), "trPr")


def add_table(doc, headers, rows, widths, size=8.5, header_size=8.5,
              band=True, align_center_cols=(), caption=None, mono_cols=()):
    """widths: 各列幅の比率または mm。合計が本文幅 170mm を超えないよう正規化する。"""
    if caption:
        cp = doc.add_paragraph()
        r = cp.add_run(caption)
        set_run_font(r, JP_GOTHIC, 9, bold=True, color=C_ACCENT)
        p_spacing(cp, before=8, after=2)
        cp.paragraph_format.keep_with_next = True

    total = float(sum(widths))
    dxa = [int(PAGE_WIDTH_DXA * w / total) for w in widths]
    diff = PAGE_WIDTH_DXA - sum(dxa)
    dxa[-1] += diff

    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _set_tbl_width(table)
    tblPr = _tbl_pr(table)
    set_table_borders(table)
    set_table_cell_margins(table)

    grid = table._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        for gc, wdt in zip(grid.findall(qn("w:gridCol")), dxa):
            gc.set(qn("w:w"), str(wdt))

    hdr = table.rows[0]
    repeat_header(hdr)
    for i, (h, wd) in enumerate(zip(headers, dxa)):
        c = hdr.cells[i]
        c.width = Emu(wd * 635)
        cell_shade(c, C_HEADBG)
        cell_valign(c)
        p = c.paragraphs[0]
        p_spacing(p, before=1, after=1)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run_font(p.add_run(str(h)), JP_GOTHIC, header_size, bold=True, color=C_ACCENT)

    for ri, row in enumerate(rows):
        tr = table.add_row()
        cant_split(tr)
        for ci, val in enumerate(row):
            c = tr.cells[ci]
            c.width = Emu(dxa[ci] * 635)
            cell_valign(c, "center")
            if band and ri % 2 == 1:
                cell_shade(c, C_BANDBG)
            p = c.paragraphs[0]
            p_spacing(p, before=1, after=1)
            if ci in align_center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            font = MONO if ci in mono_cols else JP_GOTHIC
            ea = MONO_JP if ci in mono_cols else JP_GOTHIC
            lines = str(val).split("\n")
            for li, line in enumerate(lines):
                if li:
                    br = p.add_run()
                    br.add_break()
                set_run_font(p.add_run(line), font, size, eastasia=ea)
    doc.add_paragraph()
    return table


# ---------------------------------------------------------------- コード／注記
def add_code(doc, text, size=8.5, caption=None, lang=None):
    if caption:
        cp = doc.add_paragraph()
        set_run_font(cp.add_run(caption), JP_GOTHIC, 9, bold=True, color=C_ACCENT)
        p_spacing(cp, before=8, after=2)
        cp.paragraph_format.keep_with_next = True

    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _set_tbl_width(t)
    tblPr = _tbl_pr(t)
    b = el("tblBorders")
    insert_ordered(tblPr, b, "tblPr")
    b.append(el("top", val="single", sz=4, space=0, color="C9C9C9"))
    b.append(el("left", val="single", sz=18, space=0, color="7F7F7F"))
    b.append(el("bottom", val="single", sz=4, space=0, color="C9C9C9"))
    b.append(el("right", val="single", sz=4, space=0, color="C9C9C9"))
    set_table_cell_margins(t, top=60, start=100, bottom=60, end=80)
    grid = t._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        grid.findall(qn("w:gridCol"))[0].set(qn("w:w"), str(PAGE_WIDTH_DXA))
    c = t.rows[0].cells[0]
    c.width = Emu(PAGE_WIDTH_DXA * 635)
    cell_shade(c, C_CODEBG)
    lines = text.rstrip("\n").split("\n")
    first = True
    for line in lines:
        p = c.paragraphs[0] if first else c.add_paragraph()
        first = False
        p_spacing(p, before=0, after=0, line=1.05)
        r = p.add_run(line if line else " ")
        set_run_font(r, MONO, size, eastasia=MONO_JP)
    doc.add_paragraph()
    return t


def add_note(doc, text, kind="note", title=None):
    """kind: note(青) / warn(橙) / tip(緑)"""
    conf = {
        "note": (C_NOTEBG, "2E75B6", "補足"),
        "warn": (C_WARNBG, "C55A11", "注意"),
        "tip": ("EAF6EC", "2E7D32", "ヒント"),
    }[kind]
    fill, line, deftitle = conf
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _set_tbl_width(t)
    tblPr = _tbl_pr(t)
    b = el("tblBorders")
    insert_ordered(tblPr, b, "tblPr")
    b.append(el("top", val="none", sz=0, space=0, color="auto"))
    b.append(el("left", val="single", sz=24, space=0, color=line))
    b.append(el("bottom", val="none", sz=0, space=0, color="auto"))
    b.append(el("right", val="none", sz=0, space=0, color="auto"))
    set_table_cell_margins(t, top=60, start=110, bottom=60, end=80)
    grid = t._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        grid.findall(qn("w:gridCol"))[0].set(qn("w:w"), str(PAGE_WIDTH_DXA))
    c = t.rows[0].cells[0]
    c.width = Emu(PAGE_WIDTH_DXA * 635)
    cell_shade(c, fill)
    p = c.paragraphs[0]
    p_spacing(p, before=0, after=0)
    set_run_font(p.add_run((title or deftitle) + "："), JP_GOTHIC, 9, bold=True, color=line)
    for i, line_txt in enumerate(text.split("\n")):
        if i:
            p = c.add_paragraph()
            p_spacing(p, before=0, after=0)
        set_run_font(p.add_run(line_txt), JP_GOTHIC, 9)
    doc.add_paragraph()
    return t


# ---------------------------------------------------------------- 見出し／本文
def h(doc, level, text, page_break=False):
    if page_break and level == 1:
        doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    p = doc.add_paragraph(style="Heading %d" % level)
    set_run_font(p.add_run(text), JP_GOTHIC, None, bold=True)
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p_spacing(p, before=14, after=8)
        p_border(p, edges=("bottom",), sz=12, color=C_ACCENT, space=2)
    elif level == 2:
        p_spacing(p, before=12, after=5)
    else:
        p_spacing(p, before=9, after=3)
    return p


def body(doc, text, size=10, first_indent=True, after=5):
    p = doc.add_paragraph()
    p_spacing(p, before=0, after=after, line=1.18)
    if first_indent:
        p.paragraph_format.first_line_indent = Pt(10)
    for i, line in enumerate(text.split("\n")):
        if i:
            p.add_run().add_break()
        set_run_font(p.add_run(line), JP_GOTHIC, size)
    return p


def bullets(doc, items, size=10, level=0):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Mm(6 + level * 6)
        p.paragraph_format.first_line_indent = Mm(-4)
        p_spacing(p, before=0, after=2, line=1.15)
        if isinstance(it, tuple):
            set_run_font(p.add_run(it[0]), JP_GOTHIC, size, bold=True)
            set_run_font(p.add_run(it[1]), JP_GOTHIC, size)
        else:
            set_run_font(p.add_run(it), JP_GOTHIC, size)


def numbered(doc, items, size=10):
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Mm(8)
        p.paragraph_format.first_line_indent = Mm(-8)
        p_spacing(p, before=0, after=2, line=1.15)
        set_run_font(p.add_run("%d. " % i), JP_GOTHIC, size, bold=True, color=C_ACCENT)
        if isinstance(it, tuple):
            set_run_font(p.add_run(it[0]), JP_GOTHIC, size, bold=True)
            set_run_font(p.add_run(it[1]), JP_GOTHIC, size)
        else:
            set_run_font(p.add_run(it), JP_GOTHIC, size)


def inline_code(paragraph, text, size=9):
    set_run_font(paragraph.add_run(text), MONO, size, eastasia=MONO_JP)


# ---------------------------------------------------------------- フィールド
def _field(paragraph, instr, size=10, font=JP_GOTHIC, dirty=False):
    r1 = paragraph.add_run()
    fc = el("fldChar", fldCharType="begin")
    if dirty:
        fc.set(qn("w:dirty"), "true")
    r1._r.append(fc)
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    r2._r.append(it)
    r3 = paragraph.add_run()
    r3._r.append(el("fldChar", fldCharType="separate"))
    r4 = paragraph.add_run("　")
    set_run_font(r4, font, size)
    r5 = paragraph.add_run()
    r5._r.append(el("fldChar", fldCharType="end"))
    for r in (r1, r2, r3, r5):
        set_run_font(r, font, size)


def add_toc(doc, levels="1-3"):
    p = doc.add_paragraph()
    p_spacing(p, before=0, after=0)
    _field(p, ' TOC \\o "%s" \\h \\z \\u ' % levels, dirty=True)


def fix_settings(doc):
    """python-docx 既定テンプレートの <w:zoom w:val="bestFit"/> は percent 必須属性が無く
    XSD 検査に落ちるので補う。"""
    settings = doc.settings.element
    z = settings.find(qn("w:zoom"))
    if z is not None and z.get(qn("w:percent")) is None:
        z.set(qn("w:percent"), "100")


def enable_update_fields(doc):
    """settings.xml に updateFields を入れる（savePreviewPicture と compat の間）。"""
    settings = doc.settings.element
    e = settings.find(qn("w:updateFields"))
    if e is not None:
        settings.remove(e)
    uf = el("updateFields", val="true")
    anchor = None
    for tag in ("w:compat", "w:rsids", "w:themeFontLang", "w:clrSchemeMapping"):
        anchor = settings.find(qn(tag))
        if anchor is not None:
            break
    if anchor is not None:
        anchor.addprevious(uf)
    else:
        settings.append(uf)


# ---------------------------------------------------------------- ページ設定
def setup_section(section, header_text=None, footer_text=None, first_page=False,
                  restart_page_number=None):
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Mm(20)
    section.right_margin = Mm(20)
    section.top_margin = Mm(22)
    section.bottom_margin = Mm(20)
    section.header_distance = Mm(12)
    section.footer_distance = Mm(12)

    if restart_page_number is not None:
        sectPr = section._sectPr
        old = sectPr.find(qn("w:pgNumType"))
        if old is not None:
            sectPr.remove(old)
        insert_ordered(sectPr, el("pgNumType", start=str(restart_page_number)), "sectPr")

    if header_text is not None:
        section.header.is_linked_to_previous = False
        _hf_table(section.header, [(header_text[0], "left"), (header_text[1], "right")],
                  [5.4, 4.6], bottom_border=True)

    if footer_text is not None:
        section.footer.is_linked_to_previous = False
        _hf_table(section.footer, [(footer_text, "left"), ("__PAGE__", "right")],
                  [5.5, 4.5], top_border=True)


def _hf_table(hf, cells, widths, bottom_border=False, top_border=False):
    """ヘッダー／フッターは罫線なしの表で組む。
    タブストップは Word の版や既定タブ設定の影響を受けて右端に寄らないことがあるため。"""
    p0 = hf.paragraphs[0]
    p_spacing(p0, before=0, after=0)
    for r in list(p0.runs):
        r._element.getparent().remove(r._element)
    set_run_font(p0.add_run(""), JP_GOTHIC, 1)

    t = hf.add_table(rows=1, cols=len(cells), width=Emu(PAGE_WIDTH_DXA * 635))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _set_tbl_width(t)
    tblPr = _tbl_pr(t)
    b = el("tblBorders")
    insert_ordered(tblPr, b, "tblPr")
    b.append(el("top", val="single" if top_border else "none",
                sz=4 if top_border else 0, space=1, color="BFBFBF"))
    b.append(el("left", val="none", sz=0, space=0, color="auto"))
    b.append(el("bottom", val="single" if bottom_border else "none",
                sz=4 if bottom_border else 0, space=1, color="BFBFBF"))
    b.append(el("right", val="none", sz=0, space=0, color="auto"))
    b.append(el("insideH", val="none", sz=0, space=0, color="auto"))
    b.append(el("insideV", val="none", sz=0, space=0, color="auto"))
    set_table_cell_margins(t, top=20, start=0, bottom=20, end=0)

    total = float(sum(widths))
    dxa = [int(PAGE_WIDTH_DXA * w / total) for w in widths]
    dxa[-1] += PAGE_WIDTH_DXA - sum(dxa)
    grid = t._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        for gc, wdt in zip(grid.findall(qn("w:gridCol")), dxa):
            gc.set(qn("w:w"), str(wdt))

    for i, (text, align) in enumerate(cells):
        c = t.rows[0].cells[i]
        c.width = Emu(dxa[i] * 635)
        p = c.paragraphs[0]
        p_spacing(p, before=0, after=0)
        p.alignment = (WD_ALIGN_PARAGRAPH.RIGHT if align == "right"
                       else WD_ALIGN_PARAGRAPH.CENTER if align == "center"
                       else WD_ALIGN_PARAGRAPH.LEFT)
        if text == "__PAGE__":
            _field(p, " PAGE ", size=8)
            set_run_font(p.add_run(" / "), JP_GOTHIC, 8, color=C_GREYTX)
            _field(p, " NUMPAGES ", size=8)
        else:
            set_run_font(p.add_run(text), JP_GOTHIC, 8, color=C_GREYTX)

    # 空段落は表の後ろへ移す（表の前に置くと余白が増えるため）
    t._tbl.addnext(p0._p)


def new_document(base_size=10):
    doc = Document()
    st = doc.styles
    style_font(st["Normal"], JP_GOTHIC, base_size)
    st["Normal"].paragraph_format.line_spacing = 1.15
    st["Normal"].paragraph_format.space_after = Pt(4)
    for lvl, size in ((1, 15), (2, 12.5), (3, 11)):
        s = st["Heading %d" % lvl]
        style_font(s, JP_GOTHIC, size, bold=True,
                   color=C_ACCENT if lvl == 1 else C_ACCENT2 if lvl == 2 else "44546A")
    for name in ("List Bullet", "List Number"):
        try:
            style_font(st[name], JP_GOTHIC, base_size)
        except KeyError:
            pass
    return doc


def cover(doc, title_lines, subtitle, meta_rows, doc_no, footer_note):
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p.add_run(doc_no), JP_GOTHIC, 10, color=C_GREYTX)
    p_spacing(p, after=30)

    for i, t in enumerate(title_lines):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run_font(p.add_run(t), JP_GOTHIC, 24 if i == 0 else 20, bold=True, color=C_ACCENT)
        p_spacing(p, before=0, after=4, line=1.25)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_spacing(p, before=10, after=40)
    set_run_font(p.add_run(subtitle), JP_GOTHIC, 12, color=C_ACCENT2)

    t = doc.add_table(rows=0, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    _set_tbl_width(t, 5400)
    tblPr = _tbl_pr(t)
    b = el("tblBorders")
    insert_ordered(tblPr, b, "tblPr")
    for tag in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b.append(el(tag, val="single", sz=4, space=0, color="BFBFBF"))
    set_table_cell_margins(t, top=50, start=90, bottom=50, end=90)
    for k, v in meta_rows:
        row = t.add_row()
        c0, c1 = row.cells
        c0.width = Emu(1900 * 635); c1.width = Emu(3500 * 635)
        cell_shade(c0, C_HEADBG)
        p0 = c0.paragraphs[0]; p_spacing(p0, before=1, after=1)
        set_run_font(p0.add_run(k), JP_GOTHIC, 9.5, bold=True, color=C_ACCENT)
        p1 = c1.paragraphs[0]; p_spacing(p1, before=1, after=1)
        set_run_font(p1.add_run(v), JP_GOTHIC, 9.5)
    grid = t._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        cols = grid.findall(qn("w:gridCol"))
        cols[0].set(qn("w:w"), "1900"); cols[1].set(qn("w:w"), "3500")

    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(p.add_run(footer_note), JP_GOTHIC, 9, color=C_GREYTX)


def section_title(doc, text):
    """目次に載せない大見出し（改訂履歴など）"""
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
    p = doc.add_paragraph()
    set_run_font(p.add_run(text), JP_GOTHIC, 15, bold=True, color=C_ACCENT)
    p_border(p, edges=("bottom",), sz=12, color=C_ACCENT, space=2)
    p_spacing(p, before=0, after=10)
    p_outline(p, 9)
    return p
