"""Grenzwache: sechs Schilde in einer Reihe, die Spieße gesenkt."""
from karten import *


def szene():
    e = fig('speerwache')
    reihe = []
    for i in range(6):
        h = Haltung(e.anims['idle'][1](i * .17)).rumpf(7 + i % 3, dreh=10).kopf(-9, dreh=-6 - 6 * (i % 2))
        h.greif('R', (.36, -.34, -.24 + .05 * (i % 2)), (.04, -.55 - .12 * ((i * 7) % 3), .82)).greif('L', (.0, -.56, -.68), (.04, .10, 1),
            pol=(1, .3, -.8))
        h.bein('L', vor=22 + 3 * (i % 3), knie=22, seit=7)
        reihe.append((e.fig, h, (-.50 + i * .37, i * .74), -10))
    return dict(gruppe=reihe, stimmung='burg', el=5, hoehe=2.30, mitte=1.20, belichtung=1.3, fuell=2.2)
