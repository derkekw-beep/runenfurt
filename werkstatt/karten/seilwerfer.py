"""Kerkermeister: im Glutlicht des Verlieses, lässt den Haken an der Kette vor dem Betrachter pendeln."""
from karten import *


def szene():
    e = fig('seilwerfer')
    h = Haltung(e.anims['idle'][1](0)).rumpf(4, dreh=-8).kopf(6, dreh=6)
    h.greif('R', (.42, -.72, .34), (-.1, -.2, 1), pol=(1, .3, -.3)).greif('L', (.10, -.60, -.34), (-.3, -.4, .9), pol=(1, .3, -.4))
    h.extra.update(hx=-.02, hy=-.16, hz=-.34, lang=.10, bausch=0, drall=-80)
    return dict(gruppe=[(e.fig, h, (.14, 0), 10)], stimmung='glut', el=-5, hoehe=1.85, mitte=1.30, fuell=1.5)
