"""Sturmmagier: reckt den Blitzableiter in den Himmel, der Blitz schlägt ein."""
from karten import *
from figuren.teile_e import blitzschlag


def szene():
    e = fig('blitzfaenger')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(-4, dreh=18).kopf(-8, dreh=-26).bein('L', vor=22, knie=20, seit=10).bein('R', vor=-14, knie=10, seit=10)
    h.greif('R', (.16, -.48, -.66), (-.40, -.24, .88), pol=(1, .5, -.6)).greif('L', (.44, -.40, .28), (.55, -.45, .7), pol=(1, .5, -.8)).faust('L', .10, .05)
    h.extra.update(blitz=1.5, wind=.10)
    return dict(gruppe=[(e.fig, h, (.12, 0), 10), (blitzschlag((-.6, 2.5, 4.6), (-1.0, 2.2, .3), .016, .15, 5, 4), Haltung(), (0, 0), 0)], stimmung='sturm', el=-6, hoehe=2.02, mitte=1.38, fuell=1.2)
