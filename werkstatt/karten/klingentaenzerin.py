"""Axtkriegerin: mitten in der Drehung, eine Axt vorn, eine hoch im Schwung."""
from karten import *


def szene():
    e = fig('klingentaenzerin')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(14, neig=-6, dreh=22).kopf(-6, dreh=-18)
    h.bein('L', vor=24, knie=30, seit=14, ein=-6).bein('R', vor=-28, knie=18, seit=18, ein=-24)
    h.greif('R', (.30, -.72, -.22), (.55, -.62, -.10), pol=(1, .4, .2)).greif('L', (.50, .05, .42), (.55, .30, .72), pol=(1, .5, .1))
    h.extra['wind'] = .16
    return dict(gruppe=[(e.fig, h, (.0, 0), 12)], stimmung='frost', el=2, hoehe=1.95, mitte=1.06, belichtung=.95, fuell=.6)
