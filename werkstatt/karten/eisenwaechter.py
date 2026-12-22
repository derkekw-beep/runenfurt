"""Ritter: tritt aus der Bresche, das Schwert zum Hieb erhoben, der Schild deckt die Seite."""
from karten import *


def szene():
    e = fig('eisenwaechter')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(6, dreh=-4).kopf(4, dreh=6)
    h.bein('L', vor=26, knie=28, seit=8).bein('R', vor=-20, knie=14, seit=10, ein=-20)
    h.greif('R', (.52, -.10, .34), (.04, .42, .95), pol=(1, .4, -.2)).greif('L', (.20, -.60, -.34), (.10, -.05, 1), pol=(1, .3, -.8))
    speere = summe([zylinder((x, y, -.1), (x + s, y + .2, z), .017, .012, 8) for x, y, z,
                    s in ((-1.05, 1.3, 1.9, -.22), (.95, 1.7, 2.2, .30), (1.25, 1.5, 1.5, .10))])
    extra = [(speere, S.holz('#5a4028'))] + banner((-1.02, 1.62, 1.72), .55, .95, -8, saat=3)
    return dict(gruppe=[(e.fig, h, (-.02, 0), 24)], stimmung='burg', el=-2, hoehe=1.95, mitte=1.22, extra=extra, belichtung=1.2, fuell=1.1)
