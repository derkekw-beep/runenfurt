"""Blitzkobolde: drei Mann hoch, die Spulen knistern."""
from karten import *


def szene():
    e = fig('zitterling')
    a = e.anims
    vorn = Haltung(a['idle'][1](.0)).rumpf(18, dreh=10).kopf(-26, dreh=-6)
    vorn.greif('R', (.10, -.52, -.30), (-.42, -.28, .86), pol=(1, .7, -.1)).mitgreifen('L', .28, pol=(1, .3, -.4))
    vorn.extra.update(blitz=1.6)
    return dict(gruppe=[(e.fig, vorn, (.02, 0), -14), (e.fig, a['windup'][1](1.), (-.88, .95), 6), (e.fig, a['strike'][1](.4), (.86, 1.05), -34)], stimmung='sturm', el=3, hoehe=1.72, mitte=.88, fuell=1.25)
