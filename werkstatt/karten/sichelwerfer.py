"""Axtwerfer: dreht sich eben ein, die gewaltige Doppelaxt hinter der Schulter, der Blick schon auf dem Ziel."""
from karten import *


def szene():
    e = fig('sichelwerfer')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(10, dreh=-26).kopf(-8, dreh=30, neig=3)
    h.bein('L', vor=30, knie=34, seit=14, ein=6).bein('R', vor=-12, knie=36, seit=17, ein=-26)
    h.greif('R', (.50, -.16, -.10), (-.20, .10, .96), pol=(1, .4, -.1)).arm('L', vor=58, seit=20, beuge=42).faust('L', .35, .3)
    return dict(gruppe=[(e.fig, h, (.16, 0), 10)], stimmung='wald', el=-1, hoehe=2.26, mitte=1.33, fuell=1.6, saat=7)
