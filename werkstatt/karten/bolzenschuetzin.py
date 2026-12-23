"""Armbrustschützin: gespannte Armbrust quer vor der Brust, misst den Gegner unter der Hutkrempe hervor."""
from karten import *


def szene():
    e = fig('bolzenschuetzin')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(-2, dreh=-6).kopf(-10, neig=5, dreh=-6)
    h.greif('R', (.0, -.42, -.66), (-.80, -.38, .44), pol=(1, .5, -.6)).mitgreifen('L', .40)
    return dict(gruppe=[(e.fig, h, (-.06, 0), 12)], stimmung='burg', el=-7, hoehe=1.42, mitte=1.30, fuell=1.9)
