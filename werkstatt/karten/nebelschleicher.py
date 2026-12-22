"""Schnitter: schwebt zwischen den Gräbern heran, die Sense über der Kapuze."""
from karten import *


def szene():
    e = fig('nebelschleicher')
    h = Haltung(e.anims['idle'][1](.1)).rumpf(9, dreh=12).kopf(-4, dreh=-6)
    h.greif('R', (.20, -.60, -.52), (-.14, .06, 1)).mitgreifen('L', -.34, pol=(1, .2, -.6))
    h.extra['zug'] = .22
    return dict(gruppe=[(e.fig, h, (.0, 0), -14)], stimmung='gruft', el=-3, hoehe=2.15, mitte=1.56, fuell=2.4, belichtung=1.25, dunst=1.2, saat=9)
