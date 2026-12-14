import sys
sys.dont_write_bytecode = True
from ppt_kit import *
from content_a import build_a
from content_b import build_b
from content_c import build_c

deck = Deck()
build_a(deck); build_b(deck); build_c(deck)
print('슬라이드', len(deck.slides))
for w in WARN:
    print(w)
out = str(REP / "발표" / "TCAD_서로게이트_모델선정_발표.pptx")
try:
    write_pptx(deck, out)
except PermissionError:   # PowerPoint에서 열려 있으면 새 이름으로
    out = out.replace(".pptx", "_구조추가.pptx")
    write_pptx(deck, out)
print(out)
if len(sys.argv) > 1:
    print(contact(deck, 'prev_all', per=6, cols=2, scale=0.55))
