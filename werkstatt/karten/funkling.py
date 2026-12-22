"""Blitzschädel."""
from karten import *
from figuren.teile_e import blitzschlag


def szene():
    e = fig('funkling')
    h = Haltung(e.anims['idle'][1](.2)).dreh('kopf', 'x', 14).dreh('kopf', 'y', -9).dreh('kiefer', 'x', 14).wurzel(0, 0, .12)
    h.extra.update(blitz=1.7)
    return dict(gruppe=[(e.fig, h, (0, 0), -26), (blitzschlag((1.6, 4.5, 4.2), (1.0, 4.0, .2), .022, .20, 5, 7), Haltung(), (0, 0), 0)], stimmung='sturm', el=2, hoehe=1.62, mitte=.78, fuell=1.2)
