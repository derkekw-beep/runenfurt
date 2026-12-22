"""Flammenschädel."""
from karten import *
from figuren.teile_e import feuerstelle


def szene():
    e = fig('glutling')
    h = Haltung(e.anims['idle'][1](.2)).dreh('kopf', 'x', 12).dreh('kopf', 'y', -10).dreh('kiefer', 'x', 16).wurzel(0, 0, .10)
    h.extra.update(feuer=1.15, wind=.02)
    return dict(gruppe=[(e.fig, h, (.0, 0), -24), (feuerstelle(7, .8, .13, .35, 3), Haltung(), (1.2, 2.2), 0)], stimmung='gruft', el=2, hoehe=1.62, mitte=.80, fuell=1.5)
