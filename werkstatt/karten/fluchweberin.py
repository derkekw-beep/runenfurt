"""Moorhexe: das Geweih gegen den fahlen Himmel, in der Hand sammelt sich der Fluch."""
from karten import *


def szene():
    e = fig('fluchweberin')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(4, dreh=-12).kopf(6, dreh=12, neig=5)
    h.greif('L', (.48, -.36, -.56), (.24, -.08, 1), pol=(.6, .6, -1)).greif('R', (.34, -.54, -.30), (.85, -.10, .45), pol=(1, .4, -.7)).faust('R', .25, .15)
    h.extra.update(fluch=1.1)
    return dict(gruppe=[(e.fig, h, (-.06, 0), 10)], stimmung='nacht', el=-4, hoehe=1.96, mitte=1.58, fuell=1.1, glanz=.6)
