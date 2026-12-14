import sys
sys.dont_write_bytecode=True
from ppt_kit import *
from content_a import build_a
deck=Deck()
build_a(deck)
print('슬라이드',len(deck.slides))
for w in WARN: print(w)
outs=contact(deck,'prev_a',per=6,cols=2,scale=0.55)
print(outs)
