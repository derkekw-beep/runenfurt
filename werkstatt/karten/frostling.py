"""Frostschädel."""
from karten import *
from figuren.teile_e import kristallbusch, gletschereis


def szene():
    e = fig('frostling')
    h = Haltung(e.anims['idle'][1](.2)).dreh('kopf', 'x', 12).dreh('kopf', 'y', 8).dreh('kiefer', 'x', 10).wurzel(0, 0, .06)
    eis = kristallbusch(6, .8, .10, 42, 4).verschoben(1.05, 1.0, -.1) + kristallbusch(6, .6, .08, 46, 9).verschoben(-1.0, .8, -.1)
    return dict(gruppe=[(e.fig, h, (0, 0), 24)], stimmung='frost', el=2, hoehe=1.60, mitte=.80, fuell=1.2, extra=[(eis, gletschereis())])
