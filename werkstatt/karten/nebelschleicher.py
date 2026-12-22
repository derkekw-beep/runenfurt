"""Schnitter: schwebt zwischen den Gräbern heran, die Sense über der Kapuze."""
from karten import *


def szene():
    e = fig('nebelschleicher')
    h = Haltung(e.anims['idle'][1](.1)).rumpf(14, dreh=12).kopf(-16, dreh=-10)
    h.greif('R', (.22, -.60, -.28), (-.22, -.06, 1)).mitgreifen('L', -.42, pol=(1, .2, -.6))
    h.extra['zug'] = .22
    return dict(gruppe=[(e.fig, h, (.0, 0), -14)], stimmung='gruft', el=-3, hoehe=2.55, mitte=1.46, fuell=2.4, belichtung=1.25, dunst=1.2, saat=9)
