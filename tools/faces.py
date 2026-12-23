"""Portraits, 32x32, four colours each. 0 backdrop, 1 dark line, 2 middle, 3 light."""
import numpy as np
from px import Cv, enc, rgb
SK = [('f0c090', 0), ('b87850', 1), ('885038', 2), ('f8d8b0', 3)]
def person(hair='short', bg='305868', dark='301828', cloth='c05040', skin='f0b888', age=0, look=0, extra=''):
    c = Cv(32, 32, 0, 0); a = c.a
    # shoulders
    c.disc(15.5, 34, 14, 9, 2, 1); c.rect(12, 22, 8, 5, 3); c.rect(12, 25, 8, 1, 1)
    if hair in ('long', 'hood'): c.disc(15.5, 15, 11, 13, 2 if hair == 'hood' else 1, 1)
    # head
    c.disc(15.5, 15, 8.6, 10, 3, 1)
    if 'fat' in extra: c.disc(15.5, 17, 10, 9, 3, 1)
    # ears
    if hair != 'hood' and hair != 'long': c.disc(6.8, 16, 1.6, 2.4, 3, 1); c.disc(24.2, 16, 1.6, 2.4, 3, 1)
    # eyes
    ex = look
    for x in (11, 19):
        if 'closed' in extra: c.rect(x, 16, 3, 1, 1)
        elif 'smile' in extra: c.dots([(x, 16), (x+1, 15), (x+2, 16)], 1)
        else: c.rect(x+ex, 14, 2, 3, 1); c.dot(x+ex, 14, 3)
    # brows
    if 'cross' in extra: c.line(10, 11, 13, 13, 1); c.line(21, 11, 18, 13, 1)
    elif 'sad' in extra: c.line(10, 13, 13, 11, 1); c.line(21, 13, 18, 11, 1)
    else: c.rect(10, 11, 4, 1, 1); c.rect(18, 11, 4, 1, 1)
    c.dots([(15, 18), (16, 18), (16, 17)], 2)
    if 'grin' in extra: c.rect(12, 20, 8, 1, 1); c.dots([(11, 19), (20, 19)], 1); c.rect(13, 21, 6, 1, 2)
    elif 'sad' in extra: c.rect(13, 21, 6, 1, 1); c.dots([(12, 22), (19, 22)], 1)
    else: c.rect(13, 21, 6, 1, 1)
    if age: c.dots([(9, 18), (10, 19), (22, 18), (21, 19), (12, 9), (13, 9), (18, 9), (19, 9)], 2)
    H = 1
    if hair == 'short': c.disc(15.5, 8, 9, 5, H); c.rect(6, 8, 3, 6, H); c.rect(23, 8, 3, 6, H); c.rect(9, 10, 5, 1, 3)
    if hair == 'mess':
        c.disc(15.5, 7.5, 10, 5, H)
        for x, y in ((5, 4), (9, 1), (14, 0), (20, 1), (25, 3), (27, 8), (4, 9)): c.disc(x+.5, y+3, 2, 3, H)
        c.rect(6, 8, 2, 6, H); c.rect(24, 8, 2, 6, H)
    if hair == 'long': c.disc(15.5, 7, 10, 5, H); c.rect(5, 8, 4, 16, H); c.rect(23, 8, 4, 16, H); c.line(10, 5, 14, 3, 2)
    if hair == 'bun': c.disc(15.5, 3, 5, 4, H); c.disc(15.5, 8, 9, 4, H); c.rect(6, 8, 2, 5, H); c.rect(24, 8, 2, 5, H); c.line(13, 2, 15, 1, 2)
    if hair == 'cap': c.disc(15.5, 7, 10, 6, 2, 1); c.rect(5, 9, 22, 2, 1); c.rect(3, 10, 10, 2, 1); c.rect(9, 4, 5, 1, 3)
    if hair == 'hood': a[(np.abs(a-3) < 1) & (np.mgrid[0:32, 0:32][0] < 7)] = 2; c.line(7, 8, 15, 5, 1); c.line(24, 8, 16, 5, 1)
    if hair == 'white':
        c.disc(15.5, 6, 9, 3.4, 3, 1); c.disc(6.5, 12, 3, 5, 3, 1); c.disc(24.5, 12, 3, 5, 3, 1)
    if hair == 'curl':
        for x, y in ((7, 8), (10, 5), (15, 3), (20, 5), (24, 8), (6, 13), (25, 13)): c.disc(x+.5, y+.5, 4, 4, H); c.dot(x-1, y-1, 2)
    if 'beard' in extra: c.disc(15.5, 24, 8, 6, 3, 1); c.rect(12, 21, 8, 1, 1); c.dots([(12, 25), (15, 27), (18, 25), (20, 23), (10, 23)], 2)
    if 'tash' in extra: c.rect(11, 19, 10, 2, 1)
    if 'gog' in extra: c.disc(11.5, 7, 4, 3.4, 2, 1); c.disc(19.5, 7, 4, 3.4, 2, 1); c.dots([(10, 6), (11, 5), (18, 6), (19, 5)], 3)
    if 'spec' in extra:
        for x in (11.5, 19.5): c.disc(x+.5, 15, 4, 4, 3, 1); c.rect(int(x), 14, 2, 3, 1)
        c.rect(15, 15, 2, 1, 1)
    if 'scarf' in extra: c.rect(8, 24, 16, 4, 2); c.rect(8, 24, 16, 1, 1); c.rect(8, 28, 16, 1, 1); c.rect(19, 26, 5, 6, 2); c.rect(18, 28, 1, 4, 1)
    if 'freck' in extra: c.dots([(9, 18), (11, 19), (21, 19), (22, 18)], 2)
    return c.a, (bg, dark, cloth, skin)
def screen(face, bg='182040', dark='101028', mid='58b8c8', lt='e8f8f8'):
    c = Cv(32, 32, 0, 0); c.disc(15.5, 15.5, 15, 14, 2, 1); c.disc(15.5, 15.5, 12.5, 11.5, 1); a = c.a; a[14:, :][a[14:, :] == 1] = 1
    if face == 'smile':
        for x in (10, 20): c.disc(x+.5, 13, 1.8, 2.8, 3)
        for i in range(-6, 7): c.dots([(15+i, 22-abs(i)*abs(i)//10), (15+i, 21-abs(i)*abs(i)//10)], 3)
    if face == 'flat':
        for x in (10, 20): c.rect(x-1, 13, 4, 2, 3)
        c.rect(11, 20, 10, 2, 3)
    if face == 'sorry':
        for x in (10, 20): c.disc(x+.5, 14, 1.8, 2.8, 3)
        for i in range(-5, 6): c.dots([(15+i, 19+abs(i)*abs(i)//9), (15+i, 20+abs(i)*abs(i)//9)], 3)
    return c.a, (bg, dark, mid, lt)
def moth():
    c = Cv(32, 32, 0, 0); c.disc(7, 13, 6, 9, 2, 1); c.disc(24, 13, 6, 9, 2, 1); c.disc(7, 11, 2.4, 3, 3); c.disc(24, 11, 2.4, 3, 3); c.disc(15.5, 17, 6.5, 10, 3, 1)
    for x in (12, 17): c.rect(x, 13, 2, 4, 1); c.dot(x, 13, 3)
    c.line(12, 7, 8, 1, 1); c.line(19, 7, 23, 1, 1); c.rect(13, 20, 6, 1, 1); c.rect(11, 23, 10, 1, 2); c.rect(12, 25, 8, 1, 2); return c.a, ('283048', '302040', 'd89830', 'f8e8a0')
def small(i, pal):
    """an Odd, close up: big eyes, something on its head, and always very pleased to have been found"""
    c = Cv(32, 32, 0, 0); a = c.a
    if i == 0: c.rect(15, 3, 2, 7, 1); c.disc(15.5, 3, 2.6, 2.6, 3, 1)
    if i == 1: c.line(12, 9, 8, 2, 1); c.line(19, 9, 23, 2, 1); c.disc(8, 3, 2, 2, 3, 1); c.disc(23, 3, 2, 2, 3, 1)
    if i == 2: c.rect(10, 5, 12, 2, 1); c.rect(15, 5, 2, 5, 1); c.dots([(10, 4), (21, 4)], 3)
    if i == 3: c.disc(15.5, 7, 4, 4, 2, 1); c.disc(15.5, 7, 1.6, 1.6, 3)
    if i == 4: c.rect(7, 4, 3, 7, 1); c.rect(8, 4, 1, 6, 3); c.rect(22, 4, 3, 7, 1); c.rect(23, 4, 1, 6, 3)
    c.disc(15.5, 18.5, 12.5, 10.5, 2, 1); c.disc(15.5, 17, 9.5, 7, 3, 1)
    for x in (11.5, 19.5): c.disc(x, 16, 2, 3, 1); c.dot(int(x), 14, 3)
    c.line(13, 21, 15, 22, 1); c.line(16, 22, 18, 21, 1); c.dots([(8, 19), (23, 19)], 2)
    c.rect(8, 28, 5, 3, 1); c.rect(19, 28, 5, 3, 1); c.rect(3, 18, 2, 4, 1); c.rect(27, 18, 2, 4, 1)
    return c.a, pal
def mask(kind, pal):
    c = Cv(32, 32, 0, 0)
    if kind == 'bounty':
        c.disc(15.5, 17, 14, 13, 2, 1)
        for x in (4, 11, 19, 26): c.disc(x+.5, 5, 3.4, 4.5, 3, 1)
        c.disc(10, 15, 3.2, 3.8, 3, 1); c.disc(21, 15, 3.2, 3.8, 3, 1); c.rect(9, 15, 3, 3, 1); c.rect(20, 15, 3, 3, 1)
        for i in range(-7, 8): c.dots([(15+i, 25-i*i//12)], 1); c.dot(15+i, 24-i*i//12, 3)
    if kind == 'lull':
        c.disc(15.5, 15, 14, 13, 2, 1); c.disc(11, 11, 9, 8, 3)
        for x in (9, 20):
            for i in range(-3, 4): c.dot(x+1+i, 17-abs(i)//2+1, 1); c.dot(x+1+i, 18-abs(i)//2+1, 1)
        c.disc(15.5, 24, 2.4, 1.6, 1); [c.line(x, 28, x+(i % 2)*2-1, 31, 2) for i, x in enumerate((6, 11, 16, 21, 26))]
    if kind == 'ninety':
        c.box(3, 6, 26, 22, 1, 2); c.rect(5, 1, 6, 6, 1); c.rect(6, 2, 4, 5, 2); c.rect(21, 1, 6, 6, 1); c.rect(22, 2, 4, 5, 2); c.box(6, 10, 20, 7, 1, 1); c.rect(8, 12, 6, 3, 3); c.rect(18, 12, 6, 3, 3); c.rect(7, 21, 18, 5, 1)
        for x in range(8, 25, 3): c.rect(x, 22, 2, 3, 3)
        c.dots([(4, 7), (27, 7), (4, 26), (27, 26)], 3)
    if kind == 'mercy':
        c.disc(15.5, 18, 12, 13, 3, 1); c.disc(15.5, 6, 11, 5, 3, 1); c.rect(14, 2, 4, 8, 2); c.rect(12, 4, 8, 4, 2); c.disc(11, 17, 2.4, 3, 1); c.disc(20, 17, 2.4, 3, 1); c.dot(10, 16, 3); c.dot(19, 16, 3); c.rect(6, 21, 20, 7, 2); c.rect(6, 21, 20, 1, 1); c.rect(9, 24, 14, 1, 1)
    if kind == 'barom':
        c.disc(15.5, 15.5, 15, 15, 2, 1); c.disc(15.5, 15.5, 12, 12, 3, 1)
        for i in range(12): t = i*np.pi/6; c.disc(15.5+10*np.cos(t), 15.5+10*np.sin(t), .8, .8, 1)
        c.line(16, 16, 9, 9, 1); c.line(16, 15, 9, 8, 1); c.line(16, 16, 22, 13, 2); c.disc(15.5, 15.5, 2, 2, 1); c.rect(11, 21, 10, 1, 1)
    if kind == 'jolly':
        c.disc(15.5, 18, 12, 12, 3, 1); c.disc(5, 8, 5, 5, 2, 1); c.disc(26, 8, 5, 5, 2, 1); c.disc(15.5, 5, 5, 5, 2, 1); c.disc(15.5, 18, 2.6, 2.6, 2, 1)
        for x in (9, 20): c.line(x, 11, x+2, 17, 1); c.line(x+2, 11, x, 17, 1)
        for i in range(-7, 8): c.rect(15+i, 26-i*i//9, 1, 2, 1)
        c.rect(12, 26, 8, 1, 2)
    if kind == 'curator':
        c.rect(6, 2, 20, 28, 1); c.rect(7, 3, 18, 26, 2); c.rect(9, 3, 14, 26, 3)
        for y in range(5, 28, 3): c.rect(10, y, 12, 1, 2)
        c.disc(11.5, 13, 4, 4, 3, 1); c.disc(20.5, 13, 4, 4, 3, 1); c.rect(11, 12, 2, 3, 1); c.rect(20, 12, 2, 3, 1); c.rect(15, 12, 2, 1, 1); c.rect(12, 22, 8, 1, 1)
    if kind == 'even':
        c.disc(15.5, 14, 13, 13, 3, 1); c.disc(15.5, 16, 9, 11, 2, 1); c.rect(8, 13, 16, 4, 1); c.rect(8, 13, 16, 1, 3); c.rect(12, 21, 8, 1, 1); [c.disc(x, 26, 3, 3, 3, 1) for x in (5, 26)]
    return c.a, pal
ALL = [
 ('WREN', person('mess', '305868', '482820', '30989c', 'f8c898', extra='scarf freck')), ('MOTH', moth()), ('KIND', screen('smile')), ('KFLAT', screen('flat')), ('KSORRY', screen('sorry')),
 ('JUNO', person('short', '604830', '281820', 'e09028', 'a06840', extra='gog grin')), ('BAS', person('white', '384050', '282030', '788098', 'f0c8a0', 1, extra='beard sad')), ('TAM', person('curl', '406838', '401818', 'c83838', '986040', extra='grin freck')), ('ELDER', person('bun', '403058', '302040', '9050b0', 'e8c0a0', 1, extra='spec')),
 ('MAN', person('short', '385840', '282018', '489050', 'e8b088')), ('MAN2', person('short', '583838', '201818', 'b84030', '805038', extra='tash')), ('WOM', person('long', '583848', '381820', 'c04858', 'f0c0a0', extra='smile')), ('WOM2', person('long', '383860', '181020', '8850a8', '905840')), ('OLDM', person('white', '504028', '302018', 'c88830', 'f0c8a0', 1, extra='tash')), ('OLDW', person('bun', '385038', '283028', '509058', 'e8b890', 1, extra='sad')),
 ('KID', person('mess', '405060', '302818', '48a058', 'f0c090', extra='freck')), ('GIRL', person('curl', '584060', '281028', 'e0a030', '885038', extra='grin')), ('HOOD', person('hood', '282838', '181828', '505878', 'c8a088')), ('WORK', person('cap', '503828', '281810', 'd08028', 'd89870', extra='fat')), ('SLEEP', person('long', '202848', '181830', '6070a8', 'd8b0a0', extra='closed')),
 ('BOT', screen('flat', '404048', '202830', '8898a8', 'a8f0b0')), ('BOUNTY', mask('bounty', ('183818', '102818', '58a040', 'f8d870'))), ('LULL', mask('lull', ('181838', '281848', '8860b8', 'e8c8f0'))), ('NINETY', mask('ninety', ('301810', '281008', 'b86828', 'f8c850'))), ('MERCY', mask('mercy', ('305058', '302838', 'd84858', 'f8f8f8'))), ('BAROM', mask('barom', ('4878a8', '202848', '8898b8', 'f8f8e8'))),
 ('JOLLY', mask('jolly', ('582860', '301030', 'e84878', 'f8f0e0'))), ('CURATOR', mask('curator', ('382818', '281810', 'a88048', 'f0e0b8'))), ('EVEN', mask('even', ('182040', '181828', 'd0a038', 'f8f8f0'))), ('ALL', person('hood', '203040', '101820', '40a8a0', 'e8c8a8', extra='smile')),
 ('DOT', person('bun', '304850', '401028', 'd03838', 'f0b890', extra='grin freck'))]+[
 ('ODD%d' % i, small(i, p)) for i, p in enumerate((('382838', '501020', 'd84040', 'f8d8c0'), ('283830', '103818', '48a848', 'e8f8c0'), ('303848', '202840', '7888b0', 'e8f0f8'), ('302848', '301850', '9060c0', 'f0d8f8'), ('403020', '582808', 'e8a020', 'f8f0b0')))]
FID = {n: i for i, (n, _) in enumerate(ALL)}
def data():
    o = b''
    for n, (a, p) in ALL:
        a = np.clip(a, 0, 3); o += b''.join(enc(a[y:y+8, x:x+8]) for y in range(0, 32, 8) for x in range(0, 32, 8))
        for h in p: v = rgb(h); o += bytes([v & 255, v >> 8])
        o += bytes(8)
    return o
