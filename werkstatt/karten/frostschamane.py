"""Frostmagier: stemmt sich im Schneetreiben auf den Eisstab."""
from karten import *
from figuren.teile_e import kristallbusch, gletschereis


def szene():
    e = fig('frostschamane')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(14, dreh=16).kopf(-20, dreh=-14)
    h.greif('R', (.40, -.40, -.86), (.20, -.10, 1), pol=(.6, .6, -1)).greif('L', (.10, -.66, -.10), (.55, -.2, .8), pol=(1, .3, -.7)).faust('L', .25, .15)
    eis = kristallbusch(7, 1.5, .20, 34, 4).verschoben(1.25, 1.9, -.1) + kristallbusch(6, 1.1, .16, 40, 9).verschoben(-1.35, 1.5, -.1)
    return dict(gruppe=[(e.fig, h, (.10, 0), 8)], stimmung='frost', el=-2, hoehe=1.84, mitte=1.28, fuell=2., saat=3, extra=[(eis, gletschereis())])
