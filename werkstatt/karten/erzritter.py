"""Schwarzer Ritter: schreitet aus der Glut auf den Betrachter zu, den Zweihänder geschultert."""
from karten import *


def szene():
    e = fig('erzritter')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(9, dreh=-10).kopf(12, dreh=12)
    h.bein('L', vor=24, knie=20, seit=9, ein=-10).bein('R', vor=-16, knie=18, seit=10, ein=-18)
    h.greif('R', (.10, -.52, -.34), (-.22, .52, .82), pol=(1, .3, -.7)).arm('L', vor=34, seit=24, beuge=48, hand=(-10, 0, 0)).faust('L',
        .35, .3)
    h.extra['wind'] = .14
    return dict(gruppe=[(e.fig, h, (-.02, 0), 14)], stimmung='glut', el=-7, hoehe=2.20, mitte=1.36, glanz=1.25, fuell=1.5)
