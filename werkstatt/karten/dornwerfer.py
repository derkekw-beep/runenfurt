"""Drei Speergoblins kurz vor dem Wurf."""
from karten import *
from figuren.teile_f import lege


def szene():
    e = fig('dornwerfer')
    f, a = e.fig, e.anims
    vorn = Haltung(a['idle'][1](0)).rumpf(4, dreh=-34).kopf(-8, dreh=40).bein('L', vor=34, knie=26, seit=10).bein('R', vor=-20, knie=30, seit=14, ein=-24)
    lege(f, vorn, 'R', (-.24, .16, 1.13), (.10, 1, -.14), pol=(1, .5, -.3))
    lege(f, vorn, 'L', (.20, -.40, .82), (.2, -.2, 1), pol=(1, .2, -.8)).faust('L', .25, .1)
    return dict(gruppe=[(f, vorn, (.16, 0), -24), (f, a['idle'][1](.2), (-.72, 1.15), -20), (f, a['strike'][1](.2), (.86, 1.35), -26)], stimmung='wald', el=0, hoehe=1.62, mitte=.92, fuell=1.4)
