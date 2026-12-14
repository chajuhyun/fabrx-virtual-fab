import re
import sys
sys.dont_write_bytecode = True
from ppt_kit import *
from content_15 import build_15

deck = Deck()
build_15(deck)
secs = sum(int(m) for sl in deck.slides for m in re.findall(r"\[약 (\d+)초\]", sl.notes or ""))
print('슬라이드', len(deck.slides), f'대본 합계 {secs // 60}분 {secs % 60}초')
for w in WARN:
    print(w)
out = str(REP / "발표" / "TCAD_서로게이트_발표_15분.pptx")
try:
    write_pptx(deck, out)
except PermissionError:   # PowerPoint에서 열려 있으면 새 이름으로
    out = out.replace('.pptx', '_EDA4장.pptx')
    write_pptx(deck, out)
print(out)
if len(sys.argv) > 1:
    print(contact(deck, 'prev15', per=6, cols=2, scale=0.55))
