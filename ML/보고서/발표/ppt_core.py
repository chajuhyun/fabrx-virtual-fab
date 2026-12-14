"""PPT 생성 도구. 슬라이드를 도형 목록(rect, text, image, table, chart)으로 기술하고,
(1) python-pptx 로 .pptx 를 쓰고 (2) 같은 목록을 PIL 로 그려 미리보기 PNG 를 만든다 (LibreOffice 가 없는 환경에서 글자 넘침을 확인하기 위함).
글자 폭은 Malgun Gothic 의 실제 글꼴 지표로 재서 줄바꿈과 높이를 계산한다. 넘치면 경고를 모은다.
"""
import io
import re
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt
from lxml import etree

FONT = "Malgun Gothic"
FONT_FILES = {False: "C:/Windows/Fonts/malgun.ttf", True: "C:/Windows/Fonts/malgunbd.ttf"}
W, H = 13.333, 7.5
LH = 1.33            # 줄 높이 / 글자 크기 (Malgun Gothic)
PX = 120             # 미리보기 해상도 (px/in)
MX, MY = 0.05, 0.03  # 텍스트 상자 안쪽 여백 (in)

NAVY, INK, TEAL, CORAL, AMBER = "0B2545", "1B263B", "0E9F8E", "E4572E", "F2A541"
GRAY, LIGHT, MID, WHITE = "5C6B80", "F1F5F9", "DDE6EE", "FFFFFF"
TEAL_L, CORAL_L, AMBER_L, NAVY_L = "DDF3EF", "FCE3DC", "FDF0D9", "E3EAF3"

_fcache = {}
WARN = []


def pil_font(size_pt, bold=False, scale=10):
    k = (round(size_pt * scale), bold)
    if k not in _fcache:
        _fcache[k] = ImageFont.truetype(FONT_FILES[bool(bold)], k[0])
    return _fcache[k]


def text_w(s, size, bold=False):
    """글자 폭(pt)"""
    return pil_font(size, bold).getlength(s) / 10.0


def wrap(s, width_pt, size, bold=False):
    lines = []
    for raw in s.split("\n"):
        words = raw.split(" ")
        cur = ""
        for w in words:
            t = w if not cur else cur + " " + w
            if text_w(t, size, bold) <= width_pt or not cur:
                if text_w(t, size, bold) > width_pt and not cur:           # 한 단어가 한 줄보다 긴 경우 글자 단위로 자른다
                    piece = ""
                    for ch in w:
                        if text_w(piece + ch, size, bold) > width_pt and piece:
                            lines.append(piece)
                            piece = ch
                        else:
                            piece += ch
                    cur = piece
                else:
                    cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def san(t):
    return (t.replace("cm⁻²", "/cm²").replace("cm⁻³", "/cm³").replace("−", "-").replace("⁻¹", "-1").replace("⁻", "-").replace("≥", ">=").replace("≤", "<=")) if isinstance(t, str) else t


def norm_paras(paras, size, color, bold, bullet):
    """paras -> [{'runs':[(text,{...})], 'size','color','bold','bullet','align','space'}]"""
    if isinstance(paras, str):
        paras = [paras]
    out = []
    paras = [san(p) if isinstance(p, str) else ((san(p[0]), p[1]) if isinstance(p, tuple) and isinstance(p[0], str) else ([(san(r), {}) if isinstance(r, str) else (san(r[0]), r[1]) for r in p] if isinstance(p, list) else p)) for p in paras]
    for p in paras:
        d = {"size": size, "color": color, "bold": bold, "bullet": bullet, "align": None, "space": None}
        if isinstance(p, tuple):
            p, o = p
            d.update(o)
        if isinstance(p, str):
            runs = [(p, {})]
        else:
            runs = [(r, {}) if isinstance(r, str) else r for r in p]
        d["runs"] = runs
        out.append(d)
    return out


def layout_text(paras, w_in, size, color, bold, bullet, line=1.0, space=4):
    """문단별 줄 목록과 전체 높이(in)를 계산"""
    ps = norm_paras(paras, size, color, bold, bullet)
    inner = (w_in - 2 * MX) * 72
    total = 0.0
    res = []
    for p in ps:
        sz = p["size"]
        ind = 0.28 * 72 if p["bullet"] else 0
        # 굵은 글씨가 섞이면 보수적으로 굵게 잰다
        anyb = p["bold"] or any(o.get("bold") for _, o in p["runs"])
        s = "".join(t for t, _ in p["runs"])
        lines = wrap(s, inner - ind, sz, anyb)
        res.append((p, lines))
        total += len(lines) * sz * LH * line + (p["space"] if p["space"] is not None else space)
    return res, total / 72 + 2 * MY


def rgb(h):
    return RGBColor.from_string(h)


class Slide:
    def __init__(self, deck, bg=WHITE, section="", notes=""):
        self.deck, self.bg, self.section, self.notes = deck, bg, section, notes
        self.items = []
        self.idx = len(deck.slides) + 1

    # ---- 도형
    def rect(self, x, y, w, h, fill=None, line=None, radius=None, lw=1.0, shadow=False, name=""):
        self.items.append(dict(k="rect", x=x, y=y, w=w, h=h, fill=fill, line=line, radius=radius, lw=lw, shadow=shadow, name=name))

    def oval(self, x, y, w, h, fill=None, line=None, name=""):
        self.items.append(dict(k="oval", x=x, y=y, w=w, h=h, fill=fill, line=line, name=name))

    def line(self, x1, y1, x2, y2, color=GRAY, lw=1.5, arrow=False, dash=False):
        self.items.append(dict(k="line", x1=x1, y1=y1, x2=x2, y2=y2, color=color, lw=lw, arrow=arrow, dash=dash))

    def text(self, x, y, w, h, paras, size=16, color=INK, bold=False, align="l", valign="t", bullet=False, line=1.0, space=4, check=True, name=""):
        lay, need = layout_text(paras, w, size, color, bold, bullet, line, space)
        if check and need > h + 0.02:
            first = "".join(t for t, _ in lay[0][0]["runs"])[:30]
            WARN.append(f"슬라이드 {self.idx}: 글자 넘침 (필요 {need:.2f}in > 상자 {h:.2f}in) '{first}'")
        self.items.append(dict(k="text", x=x, y=y, w=w, h=h, paras=paras, size=size, color=color, bold=bold, align=align, valign=valign, bullet=bullet, line=line, space=space, name=name))
        return need

    def image(self, path, x, y, w, h, align="c", name=""):
        self.items.append(dict(k="image", path=str(path), x=x, y=y, w=w, h=h, align=align, name=name))

    def table(self, x, y, w, cols, header, rows, size=12, fills=None, bolds=None, aligns=None, hfill=NAVY, max_h=None, name="", pad=0.06):
        """cols: 열 너비 비율 목록. fills[(r,c)] = 색 (r 은 본문 행 번호 0부터). 행 높이는 글자 폭으로 계산."""
        tot = float(sum(cols))
        cw = [w * c / tot for c in cols]
        heights = []
        header = [san(str(v)) for v in header]
        rows = [[san(str(v)) for v in r] for r in rows]
        for ri, row in enumerate([header] + rows):
            hh = 0
            for ci, v in enumerate(row):
                sz = size
                lines = wrap(str(v), (cw[ci] - 2 * pad) * 72, sz, ri == 0)
                hh = max(hh, len(lines) * sz * LH / 72 + 2 * 0.05)
            heights.append(max(hh, size * LH / 72 + 0.1))
        total = sum(heights)
        if max_h and total > max_h + 0.02:
            WARN.append(f"슬라이드 {self.idx}: 표 높이 {total:.2f}in > 허용 {max_h:.2f}in")
        self.items.append(dict(k="table", x=x, y=y, w=w, cw=cw, header=header, rows=rows, size=size, fills=fills or {}, bolds=bolds or {}, aligns=aligns, hfill=hfill, heights=heights, name=name, pad=pad))
        return total

    def chart(self, x, y, w, h, spec, name=""):
        self.items.append(dict(k="chart", x=x, y=y, w=w, h=h, spec=spec, name=name))


class Deck:
    def __init__(self):
        self.slides = []
        self.sections = []   # (이름, 시작 슬라이드 번호)

    def section(self, name):
        self.sections.append((name, len(self.slides) + 1))

    def new(self, **kw):
        s = Slide(self, **kw)
        self.slides.append(s)
        return s


# ====================================================================== PPTX 쓰기
def _set_ea(run):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        for e in rPr.findall(qn(tag)):
            rPr.remove(e)
    for tag in ("a:latin", "a:ea", "a:cs"):
        e = etree.SubElement(rPr, qn(tag))
        e.set("typeface", FONT)


def _bullet(par, indent_in=0.28):
    pPr = par._p.get_or_add_pPr()
    pPr.set("marL", str(int(indent_in * 914400)))
    pPr.set("indent", str(int(-indent_in * 914400)))
    for e in list(pPr):
        if e.tag in (qn("a:buNone"), qn("a:buChar"), qn("a:buAutoNum")):
            pPr.remove(e)
    bf = etree.SubElement(pPr, qn("a:buFont"))
    bf.set("typeface", "Arial")
    bc = etree.SubElement(pPr, qn("a:buChar"))
    bc.set("char", "•")


def _write_text(shape, it):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(MX)
    tf.margin_top = tf.margin_bottom = Inches(MY)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[it["valign"]]
    ps = norm_paras(it["paras"], it["size"], it["color"], it["bold"], it["bullet"])
    for i, p in enumerate(ps):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        al = p["align"] or it["align"]
        par.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[al]
        par.line_spacing = it["line"]
        par.space_after = Pt(p["space"] if p["space"] is not None else it["space"])
        par.space_before = Pt(0)
        if p["bullet"]:
            _bullet(par)
        for t, o in p["runs"]:
            r = par.add_run()
            r.text = t
            r.font.size = Pt(o.get("size", p["size"]))
            r.font.bold = bool(o.get("bold", p["bold"]))
            r.font.color.rgb = rgb(o.get("color", p["color"]))
            r.font.name = FONT
            _set_ea(r)


def _chart_native(slide_shapes, it):
    sp = dict(it["spec"])
    sp["cats"] = [san(c) for c in sp["cats"]]
    sp["series"] = [(san(n), v) for n, v in sp["series"]]
    if sp.get("title"):
        sp["title"] = san(sp["title"])
    cd = CategoryChartData()
    cd.categories = sp["cats"]
    for name, vals in sp["series"]:
        cd.add_series(name, vals)
    kind = sp["type"]
    ctype = {"bar": XL_CHART_TYPE.COLUMN_CLUSTERED, "barh": XL_CHART_TYPE.BAR_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS,
             "doughnut": XL_CHART_TYPE.DOUGHNUT, "pie": XL_CHART_TYPE.PIE}[kind]
    gf = slide_shapes.add_chart(ctype, Inches(it["x"]), Inches(it["y"]), Inches(it["w"]), Inches(it["h"]), cd)
    ch = gf.chart
    ch.font.size = Pt(sp.get("fs", 12))
    ch.font.name = FONT
    ch.font.color.rgb = rgb(INK)
    ch.has_title = bool(sp.get("title"))
    if sp.get("title"):
        ch.chart_title.text_frame.text = sp["title"]
        r = ch.chart_title.text_frame.paragraphs[0].runs[0]
        r.font.size = Pt(sp.get("fs", 12) + 2)
        r.font.bold = True
        r.font.name = FONT
        r.font.color.rgb = rgb(INK)
    multi = len(sp["series"]) > 1
    ch.has_legend = bool(sp.get("legend", multi or kind in ("doughnut", "pie")))
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM if kind not in ("doughnut", "pie") else XL_LEGEND_POSITION.RIGHT
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(sp.get("fs", 12))
        ch.legend.font.name = FONT
    colors = sp.get("colors") or [TEAL, CORAL, AMBER, NAVY]
    plot = ch.plots[0]
    if kind in ("bar", "barh"):
        plot.gap_width = sp.get("gap", 60)
        plot.overlap = -10 if multi else 0
    if kind in ("doughnut", "pie"):
        ser = plot.series[0]
        for i in range(len(sp["cats"])):
            pt = ser.points[i]
            pt.format.fill.solid()
            pt.format.fill.fore_color.rgb = rgb(colors[i % len(colors)])
    else:
        for i, ser in enumerate(plot.series):
            if kind == "line":
                ser.format.line.color.rgb = rgb(colors[i % len(colors)])
                ser.format.line.width = Pt(2.5)
                ser.marker.format.fill.solid()
                ser.marker.format.fill.fore_color.rgb = rgb(colors[i % len(colors)])
                ser.smooth = False
            else:
                ser.format.fill.solid()
                ser.format.fill.fore_color.rgb = rgb(colors[i % len(colors)])
                if sp.get("point_colors") and i == 0:
                    for j, c in enumerate(sp["point_colors"]):
                        pt = ser.points[j]
                        pt.format.fill.solid()
                        pt.format.fill.fore_color.rgb = rgb(c)
    if sp.get("labels", True):
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format = sp.get("numfmt", "0.00")
        dl.number_format_is_linked = False
        dl.font.size = Pt(sp.get("fs", 12))
        dl.font.name = FONT
        if kind in ("bar", "barh"):
            dl.position = XL_LABEL_POSITION.OUTSIDE_END
    if kind not in ("doughnut", "pie"):
        va, ca = ch.value_axis, ch.category_axis
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = rgb(MID)
        va.format.line.fill.background()
        va.tick_labels.font.size = Pt(sp.get("fs", 12))
        ca.tick_labels.font.size = Pt(sp.get("fs", 12))
        ca.format.line.color.rgb = rgb(GRAY)
        ca.has_major_gridlines = False
        if sp.get("ymax") is not None:
            va.maximum_scale = sp["ymax"]
        if sp.get("ymin") is not None:
            va.minimum_scale = sp["ymin"]
        if sp.get("ytitle"):
            va.has_title = True
            va.axis_title.text_frame.text = sp["ytitle"]
            rr = va.axis_title.text_frame.paragraphs[0].runs[0]
            rr.font.size = Pt(sp.get("fs", 12))
            rr.font.bold = False
            rr.font.name = FONT
        if kind == "barh":
            ca.reverse_order = True
    return gf


def write_pptx(deck, path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)
    blank = prs.slide_layouts[6]
    for s in deck.slides:
        sl = prs.slides.add_slide(blank)
        bg = sl.background.fill
        bg.solid()
        bg.fore_color.rgb = rgb(s.bg)
        for it in s.items:
            k = it["k"]
            if k in ("rect", "oval"):
                shp_t = MSO_SHAPE.OVAL if k == "oval" else (MSO_SHAPE.ROUNDED_RECTANGLE if it.get("radius") else MSO_SHAPE.RECTANGLE)
                sh = sl.shapes.add_shape(shp_t, Inches(it["x"]), Inches(it["y"]), Inches(it["w"]), Inches(it["h"]))
                if k == "rect" and it.get("radius"):
                    sh.adjustments[0] = min(0.5, it["radius"] / min(it["w"], it["h"]))
                if it["fill"]:
                    sh.fill.solid()
                    sh.fill.fore_color.rgb = rgb(it["fill"])
                else:
                    sh.fill.background()
                if it["line"]:
                    sh.line.color.rgb = rgb(it["line"])
                    sh.line.width = Pt(it.get("lw", 1.0))
                else:
                    sh.line.fill.background()
                if not it.get("shadow"):
                    spPr = sh._element.spPr
                    ef = etree.SubElement(spPr, qn("a:effectLst"))
                else:
                    spPr = sh._element.spPr
                    ef = etree.SubElement(spPr, qn("a:effectLst"))
                    sd = etree.SubElement(ef, qn("a:outerShdw"))
                    sd.set("blurRad", "76200")
                    sd.set("dist", "25400")
                    sd.set("dir", "5400000")
                    sd.set("algn", "t")
                    sd.set("rotWithShape", "0")
                    c = etree.SubElement(sd, qn("a:srgbClr"))
                    c.set("val", "0B2545")
                    a = etree.SubElement(c, qn("a:alpha"))
                    a.set("val", "18000")
                sh.name = it.get("name") or f"{k}"
                sh.text_frame.text = ""
            elif k == "line":
                cn = sl.shapes.add_connector(1, Inches(it["x1"]), Inches(it["y1"]), Inches(it["x2"]), Inches(it["y2"]))
                cn.line.color.rgb = rgb(it["color"])
                cn.line.width = Pt(it["lw"])
                ln = cn.line._get_or_add_ln()
                if it["dash"]:
                    d = etree.SubElement(ln, qn("a:prstDash"))
                    d.set("val", "dash")
                if it["arrow"]:
                    t = etree.SubElement(ln, qn("a:tailEnd"))
                    t.set("type", "triangle")
            elif k == "text":
                tb = sl.shapes.add_textbox(Inches(it["x"]), Inches(it["y"]), Inches(it["w"]), Inches(it["h"]))
                tb.name = it.get("name") or "텍스트"
                _write_text(tb, it)
            elif k == "image":
                im = Image.open(it["path"])
                iw, ih = im.size
                sc = min(it["w"] / iw, it["h"] / ih)
                pw, ph = iw * sc, ih * sc
                px_ = it["x"] + (it["w"] - pw) / 2 if it["align"] == "c" else it["x"]
                py_ = it["y"] + (it["h"] - ph) / 2
                pic = sl.shapes.add_picture(it["path"], Inches(px_), Inches(py_), Inches(pw), Inches(ph))
                pic.name = it.get("name") or "그림"
                pic._element.nvPicPr.cNvPr.set("descr", it.get("name") or "그림")
            elif k == "table":
                nr, nc = len(it["rows"]) + 1, len(it["cw"])
                gf = sl.shapes.add_table(nr, nc, Inches(it["x"]), Inches(it["y"]), Inches(sum(it["cw"])), Inches(sum(it["heights"])))
                gf.name = it.get("name") or "표"
                tbl = gf.table
                tblPr = tbl._tbl.tblPr
                tblPr.set("firstRow", "0")
                tblPr.set("bandRow", "0")
                for ci, wv in enumerate(it["cw"]):
                    tbl.columns[ci].width = Inches(wv)
                for ri, hv in enumerate(it["heights"]):
                    tbl.rows[ri].height = Inches(hv)
                for ri, row in enumerate([it["header"]] + it["rows"]):
                    for ci, v in enumerate(row):
                        c = tbl.cell(ri, ci)
                        c.margin_left = c.margin_right = Inches(it["pad"])
                        c.margin_top = c.margin_bottom = Inches(0.04)
                        c.vertical_anchor = MSO_ANCHOR.MIDDLE
                        c.fill.solid()
                        if ri == 0:
                            c.fill.fore_color.rgb = rgb(it["hfill"])
                        else:
                            f = it["fills"].get((ri - 1, ci)) or it["fills"].get((ri - 1, None)) or (LIGHT if (ri % 2 == 0) else WHITE)
                            c.fill.fore_color.rgb = rgb(f)
                        tf = c.text_frame
                        tf.word_wrap = True
                        par = tf.paragraphs[0]
                        al = (it["aligns"][ci] if it["aligns"] else "l")
                        par.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[al]
                        r = par.add_run()
                        r.text = str(v)
                        r.font.size = Pt(it["size"])
                        bold = ri == 0 or it["bolds"].get((ri - 1, ci)) or it["bolds"].get((ri - 1, None))
                        r.font.bold = bool(bold)
                        r.font.color.rgb = rgb(WHITE if ri == 0 else INK)
                        r.font.name = FONT
                        _set_ea(r)
            elif k == "chart":
                gf = _chart_native(sl.shapes, it)
                gf.name = it.get("name") or "차트"
        if s.notes:
            sl.notes_slide.notes_text_frame.text = s.notes
    prs.save(path)
    _post(deck, path)


def _post(deck, path):
    """테마 글꼴·색 교체, 구역(section) 추가"""
    tmp = str(path) + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        ids = None
        for it in zin.infolist():
            data = zin.read(it.filename)
            if re.match(r"ppt/theme/theme\d+\.xml", it.filename):
                x = data.decode("utf-8")
                x = re.sub(r'(<a:majorFont>\s*<a:latin typeface=")[^"]*', r"\g<1>" + FONT, x)
                x = re.sub(r'(<a:minorFont>\s*<a:latin typeface=")[^"]*', r"\g<1>" + FONT, x)
                x = re.sub(r'(<a:ea typeface=")[^"]*', r"\g<1>" + FONT, x)
                pal = {"dk2": NAVY, "lt2": LIGHT, "accent1": TEAL, "accent2": CORAL, "accent3": AMBER, "accent4": NAVY, "accent5": GRAY, "accent6": "7BC8BD"}
                for k, v in pal.items():
                    x = re.sub(rf"(<a:{k}>\s*<a:srgbClr val=\")[0-9A-Fa-f]{{6}}", r"\g<1>" + v, x)
                data = x.encode("utf-8")
            if it.filename == "ppt/presentation.xml" and deck.sections:
                x = data.decode("utf-8")
                sld_ids = re.findall(r'<p:sldId id="(\d+)"', x)
                secs = []
                starts = deck.sections + [("", len(sld_ids) + 1)]
                import uuid
                for i, (name, st) in enumerate(deck.sections):
                    en = starts[i + 1][1]
                    ids_ = "".join(f'<p14:sldId id="{sld_ids[j - 1]}"/>' for j in range(st, en))
                    secs.append(f'<p14:section name="{name}" id="{{{str(uuid.uuid4()).upper()}}}"><p14:sldIdLst>{ids_}</p14:sldIdLst></p14:section>')
                ext = ('<p:extLst><p:ext uri="{521415D9-36F7-43E2-AB2F-B90AF26B5E84}"><p14:sectionLst xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main">'
                       + "".join(secs) + "</p14:sectionLst></p:ext></p:extLst>")
                if "<p:extLst>" in x:
                    x = x.replace("</p:extLst>", ext[len("<p:extLst>"):], 1) if False else re.sub(r"<p:extLst>.*?</p:extLst>", lambda m: m.group(0).replace("</p:extLst>", ext[len("<p:extLst>"):-len("</p:extLst>")] + "</p:extLst>"), x, flags=re.S)
                else:
                    x = x.replace("</p:presentation>", ext + "</p:presentation>")
                data = x.encode("utf-8")
            zout.writestr(it, data)
    Path(tmp).replace(path)


# ====================================================================== 미리보기
def _chart_png(spec, w_in, h_in):
    spec = dict(spec)
    spec["cats"] = [san(c) for c in spec["cats"]]
    spec["series"] = [(san(n), v) for n, v in spec["series"]]
    if spec.get("title"):
        spec["title"] = san(spec["title"])
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=100)
    kind = spec["type"]
    colors = ["#" + c for c in (spec.get("colors") or [TEAL, CORAL, AMBER, NAVY])]
    cats = spec["cats"]
    fs = spec.get("fs", 12) * 0.9
    plt.rcParams["font.family"] = "Malgun Gothic"
    if kind in ("doughnut", "pie"):
        vals = spec["series"][0][1]
        ax.pie(vals, labels=[f"{c}\n{v}" for c, v in zip(cats, vals)], colors=colors[: len(vals)], wedgeprops=dict(width=0.45 if kind == "doughnut" else 1), textprops=dict(fontsize=fs))
    else:
        n = len(spec["series"])
        import numpy as np
        x = np.arange(len(cats))
        if kind == "bar":
            bw = 0.8 / n
            for i, (nm, vals) in enumerate(spec["series"]):
                cs = colors[i % len(colors)]
                bars = ax.bar(x + i * bw - 0.4 + bw / 2, vals, bw, label=nm, color=cs)
                if spec.get("point_colors") and i == 0:
                    for b, c in zip(bars, spec["point_colors"]):
                        b.set_color("#" + c)
                if spec.get("labels", True):
                    for b, v in zip(bars, vals):
                        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{v:.2f}", ha="center", va="bottom", fontsize=fs * 0.8)
            ax.set_xticks(x)
            ax.set_xticklabels(cats, fontsize=fs)
        elif kind == "barh":
            bw = 0.8 / n
            for i, (nm, vals) in enumerate(spec["series"]):
                bars = ax.barh(x + i * bw - 0.4 + bw / 2, vals, bw, label=nm, color=colors[i % len(colors)])
                if spec.get("labels", True):
                    for b, v in zip(bars, vals):
                        ax.text(b.get_width(), b.get_y() + b.get_height() / 2, f" {v:.0f}", va="center", fontsize=fs * 0.8)
            ax.set_yticks(x)
            ax.set_yticklabels(cats, fontsize=fs)
            ax.invert_yaxis()
        else:
            for i, (nm, vals) in enumerate(spec["series"]):
                ax.plot(cats, vals, marker="o", label=nm, color=colors[i % len(colors)])
            ax.tick_params(labelsize=fs)
        if spec.get("ymax") is not None:
            (ax.set_ylim if kind != "barh" else ax.set_xlim)(spec.get("ymin", 0), spec["ymax"])
        if n > 1 or spec.get("legend"):
            ax.legend(fontsize=fs * 0.9)
        ax.grid(axis="y" if kind != "barh" else "x", color="#DDE6EE")
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
    if spec.get("title"):
        ax.set_title(spec["title"], fontsize=fs + 1)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")


def render(slide):
    im = Image.new("RGB", (int(W * PX), int(H * PX)), "#" + slide.bg)
    d = ImageDraw.Draw(im)
    for it in slide.items:
        k = it["k"]
        if k in ("rect", "oval"):
            box = [it["x"] * PX, it["y"] * PX, (it["x"] + it["w"]) * PX, (it["y"] + it["h"]) * PX]
            f = "#" + it["fill"] if it["fill"] else None
            ln = "#" + it["line"] if it["line"] else None
            if k == "oval":
                d.ellipse(box, fill=f, outline=ln, width=2)
            elif it.get("radius"):
                d.rounded_rectangle(box, radius=it["radius"] * PX, fill=f, outline=ln, width=max(1, int(it.get("lw", 1))))
            else:
                d.rectangle(box, fill=f, outline=ln, width=max(1, int(it.get("lw", 1))))
        elif k == "line":
            d.line([it["x1"] * PX, it["y1"] * PX, it["x2"] * PX, it["y2"] * PX], fill="#" + it["color"], width=max(1, int(it["lw"])))
            if it["arrow"]:
                import math
                a = math.atan2(it["y2"] - it["y1"], it["x2"] - it["x1"])
                x2, y2 = it["x2"] * PX, it["y2"] * PX
                for da in (2.6, -2.6):
                    d.line([x2, y2, x2 + 12 * math.cos(a + da), y2 + 12 * math.sin(a + da)], fill="#" + it["color"], width=2)
        elif k == "text":
            lay, need = layout_text(it["paras"], it["w"], it["size"], it["color"], it["bold"], it["bullet"], it["line"], it["space"])
            y = it["y"] + MY
            if it["valign"] == "m":
                y = it["y"] + (it["h"] - need) / 2 + MY
            elif it["valign"] == "b":
                y = it["y"] + it["h"] - need + MY
            for p, lines in lay:
                sz = p["size"]
                anyb = p["bold"] or any(o.get("bold") for _, o in p["runs"])
                f = ImageFont.truetype(FONT_FILES[bool(anyb)], int(round(sz * PX / 72)))
                ind = 0.28 if p["bullet"] else 0
                col = "#" + p["color"]
                for li, ln in enumerate(lines):
                    al = p["align"] or it["align"]
                    wpx = f.getlength(ln)
                    x0 = (it["x"] + MX + ind) * PX
                    avail = (it["w"] - 2 * MX - ind) * PX
                    if al == "c":
                        x0 += (avail - wpx) / 2
                    elif al == "r":
                        x0 += avail - wpx
                    d.text((x0, y * PX), ln, font=f, fill=col)
                    if p["bullet"] and li == 0:
                        d.text(((it["x"] + MX) * PX, y * PX), "•", font=f, fill=col)
                    y += sz * LH * it["line"] / 72
                y += (p["space"] if p["space"] is not None else it["space"]) / 72
        elif k == "image":
            try:
                src = Image.open(it["path"]).convert("RGB")
            except Exception:
                continue
            sc = min(it["w"] * PX / src.width, it["h"] * PX / src.height)
            nw, nh = int(src.width * sc), int(src.height * sc)
            src = src.resize((max(1, nw), max(1, nh)))
            px_ = it["x"] * PX + (it["w"] * PX - nw) / 2 if it["align"] == "c" else it["x"] * PX
            py_ = it["y"] * PX + (it["h"] * PX - nh) / 2
            im.paste(src, (int(px_), int(py_)))
        elif k == "table":
            x, y = it["x"], it["y"]
            for ri, row in enumerate([it["header"]] + it["rows"]):
                hh = it["heights"][ri]
                xx = x
                for ci, v in enumerate(row):
                    if ri == 0:
                        fl = it["hfill"]
                    else:
                        fl = it["fills"].get((ri - 1, ci)) or it["fills"].get((ri - 1, None)) or (LIGHT if ri % 2 == 0 else WHITE)
                    d.rectangle([xx * PX, y * PX, (xx + it["cw"][ci]) * PX, (y + hh) * PX], fill="#" + fl, outline="#FFFFFF")
                    bold = ri == 0 or it["bolds"].get((ri - 1, ci)) or it["bolds"].get((ri - 1, None))
                    f = ImageFont.truetype(FONT_FILES[bool(bold)], int(round(it["size"] * PX / 72)))
                    lines = wrap(str(v), (it["cw"][ci] - 2 * it["pad"]) * 72, it["size"], bool(bold))
                    ty = y + (hh - len(lines) * it["size"] * LH / 72) / 2
                    al = it["aligns"][ci] if it["aligns"] else "l"
                    for ln in lines:
                        wpx = f.getlength(ln)
                        tx = (xx + it["pad"]) * PX
                        if al == "c":
                            tx += ((it["cw"][ci] - 2 * it["pad"]) * PX - wpx) / 2
                        elif al == "r":
                            tx += (it["cw"][ci] - 2 * it["pad"]) * PX - wpx
                        d.text((tx, ty * PX), ln, font=f, fill="#" + (WHITE if ri == 0 else INK))
                        ty += it["size"] * LH / 72
                    xx += it["cw"][ci]
                y += hh
            if y > H - 0.35:
                WARN.append(f"슬라이드 {slide.idx}: 표가 슬라이드 아래 여백을 넘음 (끝 {y:.2f}in)")
        elif k == "chart":
            c = _chart_png(it["spec"], it["w"], it["h"]).resize((int(it["w"] * PX), int(it["h"] * PX)))
            im.paste(c, (int(it["x"] * PX), int(it["y"] * PX)))
    return im


def contact(deck, out_prefix, per=6, cols=2, scale=0.5):
    ims = [render(s) for s in deck.slides]
    outs = []
    for i in range(0, len(ims), per):
        grp = ims[i:i + per]
        w, h = int(ims[0].width * scale), int(ims[0].height * scale)
        rows = (len(grp) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8), "#888888")
        for j, g in enumerate(grp):
            sheet.paste(g.resize((w, h)), (8 + (j % cols) * (w + 8), 8 + (j // cols) * (h + 8)))
        p = f"{out_prefix}_{i // per + 1:02d}.png"
        sheet.save(p)
        outs.append(p)
    return outs
