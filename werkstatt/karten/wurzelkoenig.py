"""Totenkönig: steht reglos da, das Richtschwert erhoben, und blickt auf seine Feinde herab."""
from karten import *


def szene():
    e = fig('wurzelkoenig')
    h = Haltung(e.anims['idle'][1](0)).rumpf(-2, dreh=14).kopf(10, neig=4, dreh=-10)
    h.greif('R', (.16, -.62, -.16), (.16, -.12, 1), pol=(1, .4, -.4)).arm('L', vor=48, seit=30, beuge=62, hand=(-30, 0, 0)).faust('L', .45, .3)
    return dict(gruppe=[(e.fig, h, (.0, 0), -14)], stimmung='nacht', el=-5, hoehe=2.25, mitte=1.92, fuell=1.7, glanz=1.1, saat=8)
