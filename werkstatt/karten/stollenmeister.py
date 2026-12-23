"""Stollenmeister: stemmt den laufenden Bohrer nach vorn, hinter ihm steht der Kessel unter Dampf."""
from karten import *


def szene():
    e = fig('stollenmeister')
    h = Haltung(e.anims['idle'][1](.2)).kopf(-4, dreh=24)
    h.extra['dreh'] = .3
    return dict(gruppe=[(e.fig, h, (.24, 0), -28)], stimmung='glut', el=5, hoehe=1.78, mitte=1.02, fuell=1.6, saat=22)
