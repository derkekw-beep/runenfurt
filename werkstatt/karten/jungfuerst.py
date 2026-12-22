"""Fürst: legt an, hinter ihm steht riesig die Leibwache."""
from karten import *


def szene():
    e, w = fig('jungfuerst'), fig('leibwaechterin')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(4, dreh=-4).kopf(2, dreh=8)
    h.greif('R', (.04, -.40, -.62), (-.62, -.52, .34), pol=(1, .5, -.4)).mitgreifen('L', .30)
    g = Haltung(w.anims['idle'][1](.2)).kopf(8, dreh=12).greif('R', (-.02, -.52, -.52), (.10, -.02, 1), pol=(1, .5, -.6))
    return dict(gruppe=[(e.fig, h, (-.10, 0), 14), (w.fig, g, (.42, 1.05), 4, 1.10)], stimmung='burg', el=1, hoehe=1.72, mitte=1.28,
                belichtung=1.2, fuell=1.7)
