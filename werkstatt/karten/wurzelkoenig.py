"""Totenkönig: das Richtschwert erhoben, die Klaue gebietend ausgestreckt, blickt er auf seine Feinde herab."""
from karten import *


def szene():
    e = fig('wurzelkoenig')
    h = Haltung(e.anims['idle'][1](0)).rumpf(-2, dreh=14).kopf(10, neig=4, dreh=-10)
    h.greif('R', (.16, -.62, -.16), (.16, -.12, 1), pol=(1, .4, -.4)).arm('L', vor=50, seit=6, beuge=50, hand=(-20, 80, 0)).faust('L', .35, .3)
    return dict(gruppe=[(e.fig, h, (.0, 0), -14)], stimmung='nacht', el=-5, hoehe=2.30, mitte=1.86, fuell=2.6, belichtung=1.35, glanz=1.1, saat=8)
