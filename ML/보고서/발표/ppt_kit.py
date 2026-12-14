"""슬라이드 틀과 자주 쓰는 구성 요소 (표지, 구역 표지, 제목 틀, 카드, 숫자 강조, 흐름, 표 색칠 규칙)."""
import importlib.util
import sys
from pathlib import Path

from docx import Document

from ppt_core import *   # noqa

HERE = Path(__file__).resolve().parent
REP = HERE.parent
ML = REP.parent
ROOT = ML.parent

# ---- 보고서 모듈(데이터 읽기)과 본문(발표자 노트용)
sys.dont_write_bytecode = True
_spec = importlib.util.spec_from_file_location("rep", REP / "통합보고서_만들기.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

_doc = Document(REP / "TCAD_서로게이트_모델선정_통합보고서.docx")
SEC = {}
_cur = None
from docx.table import Table
from docx.text.paragraph import Paragraph
for child in _doc.element.body.iterchildren():
    if child.tag.endswith("}p"):
        p = Paragraph(child, _doc)
        if p.style.name.startswith("Heading"):
            _cur = p.text.strip()
            SEC.setdefault(_cur, [])
        elif _cur and p.text.strip():
            SEC[_cur].append(p.text.strip())


def N(*heads, extra=""):
    """보고서의 해당 절 본문을 그대로 발표자 노트로"""
    out = []
    for h in heads:
        out.append(f"[{h}]")
        out.extend(SEC.get(h, []))
    if extra:
        out.append(extra)
    return "\n\n".join(out)


FIG = {
    "cover": ML / "EDA" / "결과" / "그림1_입력커버리지.png",
    "out": ML / "EDA" / "결과" / "그림2_출력분포.png",
    "corr": ML / "EDA" / "결과" / "그림3_상관.png",
    "knob": ML / "EDA" / "결과" / "그림4_노브별출력.png",
    "spec": ML / "보고서" / "그림" / "spec_map.png",
    "snr": ML / "보고서" / "그림" / "snr.png",
    "cmp": ML / "보고서" / "그림" / "통합_후보비교.png",
    "unc": ML / "보고서" / "그림" / "통합_불확실도.png",
    "ovf": ML / "보고서" / "그림" / "통합_과적합.png",
    "lc": ML / "보고서" / "그림" / "통합_학습곡선.png",
    "pv": ML / "보고서" / "그림" / "통합_예측vs실제.png",
    "dom": ML / "간의_TCAD_GP" / "결과" / "영역점검_도즈vs에피.png",
}


# ---------------------------------------------------------------- 틀
def fit_size(text, w_in, sizes=(28, 26, 24, 22, 20), bold=True):
    for s in sizes:
        if len(wrap(text, (w_in - 2 * MX) * 72, s, bold)) == 1:
            return s
    return sizes[-1]


def frame(deck, title, sec, lead=None, notes="", dark=False):
    s = deck.new(bg=NAVY if dark else WHITE, section=sec, notes=notes)
    sz = fit_size(title, 12.1)
    s.text(0.6, 0.38, 12.1, 0.8, title, size=sz, bold=True, color=WHITE if dark else NAVY, valign="m", name="제목")
    if lead:
        s.text(0.6, 1.14, 12.1, 0.5, lead, size=16, color="B7C4D6" if dark else GRAY, name="부제")
    s.text(0.6, 7.06, 9, 0.3, sec, size=10, color="9FB0C5" if dark else GRAY, check=False, name="구역")
    s.text(12.0, 7.06, 0.75, 0.3, str(s.idx), size=10, color="9FB0C5" if dark else GRAY, align="r", check=False, name="쪽번호")
    return s


def title_slide(deck, title, sub, meta):
    s = deck.new(bg=NAVY, section="표지", notes=N("요약"))
    s.rect(0.0, 0.0, 4.2, 7.5, fill="0E3A5F")
    # 모티브: 겹친 원
    s.oval(0.55, 1.2, 2.2, 2.2, fill=TEAL)
    s.oval(1.7, 2.3, 2.0, 2.0, fill=CORAL)
    s.oval(0.8, 3.4, 1.7, 1.7, fill=AMBER)
    s.text(0.6, 5.6, 3.4, 0.9, "TCAD → 서로게이트", size=16, color="CFE3F5", bold=True, check=False)
    s.text(4.8, 1.7, 7.9, 2.4, title, size=38, bold=True, color=WHITE, valign="m", name="제목")
    s.text(4.8, 4.2, 7.9, 1.0, sub, size=20, color="B7D7F0", name="부제")
    s.text(4.8, 5.6, 7.9, 1.2, meta, size=14, color="9FB0C5", space=4, name="정보")
    return s


def divider(deck, num, title, sub, notes=""):
    s = deck.new(bg=NAVY, section=title, notes=notes)
    s.oval(9.3, 1.0, 3.6, 3.6, fill="0E3A5F")
    s.text(9.3, 1.0, 3.6, 3.6, str(num), size=120, bold=True, color=TEAL, align="c", valign="m", check=False, name="번호")
    s.text(0.9, 2.6, 8.0, 1.2, title, size=40, bold=True, color=WHITE, valign="m", name="제목")
    s.text(0.9, 3.9, 8.0, 1.2, sub, size=18, color="B7D7F0", name="부제")
    s.text(12.0, 7.06, 0.75, 0.3, str(s.idx), size=10, color="9FB0C5", align="r", check=False, name="쪽번호")
    return s


# ---------------------------------------------------------------- 구성 요소
def card(s, x, y, w, h, head, body, color=TEAL, num=None, size=14, hsize=16, fill=LIGHT, body_bullet=False):
    s.rect(x, y, w, h, fill=fill, radius=0.12, shadow=True, name="카드")
    ox = 0.25
    if num is not None:
        s.oval(x + 0.2, y + 0.2, 0.52, 0.52, fill=color, name="번호")
        s.text(x + 0.2, y + 0.2, 0.52, 0.52, str(num), size=16, bold=True, color=WHITE, align="c", valign="m", check=False)
        ox = 0.85
    hh = 0.55
    s.text(x + ox, y + 0.16, w - ox - 0.15, hh, head, size=hsize, bold=True, color=NAVY, valign="m")
    s.text(x + 0.22, y + 0.82, w - 0.44, h - 0.92, body, size=size, color=INK, bullet=body_bullet, space=4)


def kpi(s, x, y, w, h, big, label, color=TEAL, bsize=40, lsize=14, fill=LIGHT, sub=None):
    s.rect(x, y, w, h, fill=fill, radius=0.12, shadow=True, name="수치 카드")
    s.text(x + 0.1, y + 0.12, w - 0.2, h * 0.5, big, size=bsize, bold=True, color=color, align="c", valign="m")
    s.text(x + 0.15, y + h * 0.55, w - 0.3, h * 0.42, label, size=lsize, color=INK, align="c")


def chip(s, x, y, w, h, text, fill=TEAL, color=WHITE, size=14, bold=True, radius=0.1):
    s.rect(x, y, w, h, fill=fill, radius=radius, name="칩")
    s.text(x, y, w, h, text, size=size, bold=bold, color=color, align="c", valign="m")


def arrow(s, x1, y1, x2, y2, color=GRAY, lw=2.0):
    s.line(x1, y1, x2, y2, color=color, lw=lw, arrow=True)


def flow(s, x, y, w, h, steps, gap=0.45, colors=None, size=14, hsize=15):
    """steps: [(머리말, 본문)] 가로 흐름"""
    n = len(steps)
    bw = (w - gap * (n - 1)) / n
    for i, (hd, bd) in enumerate(steps):
        bx = x + i * (bw + gap)
        col = (colors or [TEAL, NAVY, CORAL, AMBER, GRAY, TEAL, NAVY])[i % 7]
        s.rect(bx, y, bw, h, fill=LIGHT, radius=0.1, shadow=True, name="단계")
        s.rect(bx, y, bw, 0.55, fill=col, radius=0.1, name="단계 머리")
        s.rect(bx, y + 0.3, bw, 0.25, fill=col, name="단계 머리 아래")
        s.text(bx, y, bw, 0.55, hd, size=hsize, bold=True, color=WHITE, align="c", valign="m")
        s.text(bx + 0.1, y + 0.65, bw - 0.2, h - 0.75, bd, size=size, color=INK, space=3)
        if i < n - 1:
            arrow(s, bx + bw + 0.05, y + h / 2, bx + bw + gap - 0.05, y + h / 2, color=GRAY)


def bullets(s, x, y, w, h, items, size=16, color=INK, space=8, bold_first=False):
    s.text(x, y, w, h, items, size=size, color=color, bullet=True, space=space)


def callout(s, x, y, w, h, text, fill=TEAL_L, color=NAVY, size=16, bold=True):
    s.rect(x, y, w, h, fill=fill, radius=0.12, name="강조")
    s.text(x + 0.2, y, w - 0.4, h, text, size=size, bold=bold, color=color, valign="m")


def heat(v, lo, hi, good=True):
    """상관 등 값의 크기에 따른 칸 색"""
    a = min(1.0, abs(v) / hi)
    if a > 0.75:
        return "BFE6DF" if v > 0 else "F8C9BB"
    if a > 0.4:
        return "DDF3EF" if v > 0 else "FCE3DC"
    return None


def fmt(v, d=2):
    return "-" if v is None else f"{v:.{d}f}"


def hcard(s, x, y, w, h, head, body, color=TEAL, size=14, hsize=16, hw=2.2, fill=LIGHT):
    """머리말이 왼쪽, 본문이 오른쪽인 가로 카드"""
    s.rect(x, y, w, h, fill=fill, radius=0.1, shadow=True, name="가로 카드")
    s.rect(x, y, hw, h, fill=color, radius=0.1, name="가로 카드 머리")
    s.rect(x + hw - 0.15, y, 0.15, h, fill=color, name="가로 카드 머리 오른쪽")
    s.text(x + 0.05, y, hw - 0.1, h, head, size=hsize, bold=True, color=WHITE, align="c", valign="m")
    s.text(x + hw + 0.15, y, w - hw - 0.25, h, body, size=size, color=INK, valign="m")


def pic_h(key, w):
    from PIL import Image as _I
    im = _I.open(FIG[key])
    return w * im.size[1] / im.size[0]
