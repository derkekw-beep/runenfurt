"""Sturmmagier: reckt den Blitzableiter in den Himmel, der Blitz schlägt ein."""
from karten import *
from figuren.teile_e import blitzschlag


def szene():
    e = fig('blitzfaenger')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(-4, dreh=18).kopf(-8, dreh=-14).bein('L', vor=22, knie=20, seit=10).bein('R', vor=-14, knie=10, seit=10)
    h.greif('R', (.42, -.42, .30), (.20, -.02, 1), pol=(1, .3, -.6)).greif('L', (.42, -.62, -.18), (.7, -.4, .6), pol=(1, .5, -.4)).faust('L', .10, .05)
    h.extra.update(blitz=1.5, wind=.10)
    return dict(gruppe=[(e.fig, h, (.12, 0), 10), (blitzschlag((.5, 1.5, 4.2), (-.75, 1.2, 1.9), .016, .15, 5, 4), Haltung(), (0, 0), 0)], stimmung='sturm', el=-6, hoehe=2.02, mitte=1.46, fuell=1.2)
