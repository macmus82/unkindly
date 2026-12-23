"""The whole world, region by region."""
from build import MAPS, SEEN
from fieldmap import RG, link
import places1, r2, r3, r4, r5, r6, r7, r8, r9
START = ('in1', 44, 4)
TRAMS = {n: tuple(r.at['l'][i]+i for i in (0, 1)) if 0 else (r.at['l'][0], r.at['l'][1]+1) for n, r in RG.items() if 'l' in r.at}
import sky      # the mail runs come last: a saved game knows its map by number
import night     # and the night shift after them
import first     # and the first night after that, although it is where everybody begins
import chalk     # what Dot has drawn
import odds      # and who is hiding
import story_hats      # and what everybody says about hats
import story_swap      # and what everybody wants in return
import fish      # and what bites
import story_moth      # and what Moth thinks about it
link()
