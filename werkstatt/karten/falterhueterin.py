"""Vampirin: grüßt mit dem Rapier, die Fledermäuse lösen sich aus dem Mantel."""
from karten import *


def szene():
    e = fig('falterhueterin')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(-3, dreh=-20).kopf(3, dreh=16, neig=4)
    h.greif('R', (.10, -.52, -.40), (.26, -.12, 1), pol=(.8, .4, -.8)).greif('L', (.42, -.20, -.50), (.4, -.6, .6), pol=(1, .5, -.3)).faust('L', .3, .2)
    h.extra.update(schwarm=1.0)
    return dict(gruppe=[(e.fig, h, (.02, 0), 14)], stimmung='nacht', el=-4, hoehe=1.70, mitte=1.45, fuell=1.35)
