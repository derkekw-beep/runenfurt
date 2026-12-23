"""Bombenskelett: holt zum Wurf aus, die Lunte schon am Docht."""
from karten import *


def szene():
    e = fig('zuendler')
    h = Haltung(e.anims['idle'][1](0)).rumpf(4, neig=-6, dreh=-16).kopf(-8, neig=8, dreh=14).dreh('kiefer', 'x', 18)
    h.greif('R', (.30, -.30, .52), (1, .25, .0), pol=(1, .3, -.8)).greif('L', (-.22, -.74, -.12), (-.38, -.05, 1)).faust('L')
    h.bein('L', vor=26, knie=22, seit=8).bein('R', vor=-16, knie=22, seit=10)
    return dict(gruppe=[(e.fig, h, (.20, 0), -8)], stimmung='burg', el=-2, hoehe=1.50, mitte=1.14, fuell=2.2, belichtung=1.2, saat=4)
