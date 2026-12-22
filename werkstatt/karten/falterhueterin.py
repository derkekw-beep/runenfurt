"""Vampirin: grüßt mit dem Rapier, die Fledermäuse lösen sich aus dem Mantel."""
from karten import *


def szene():
    e = fig('falterhueterin')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(-2, dreh=-34).kopf(9, dreh=30, neig=6)
    h.greif('R', (.24, -.56, -.66), (.22, -.10, 1), pol=(.9, .3, -.7)).greif('L', (-.02, -.52, -.42), (-.6, -.3, .7), pol=(1, .4, -.6)).faust('L', .35, .25)
    h.extra.update(schwarm=1.0, wind=.05)
    return dict(gruppe=[(e.fig, h, (.04, 0), 10)], stimmung='nacht', el=-5, hoehe=1.76, mitte=1.43, fuell=1.0, glanz=.6)
