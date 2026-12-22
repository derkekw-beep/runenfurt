"""Bogenschützen: der Ältere im vollen Auszug, hinter ihm legt der zweite eben an."""
from karten import *


def szene():
    e = fig('waldlaeufer')
    a = e.anims
    vorn = a['windup'][1](1)
    return dict(gruppe=[(e.fig, vorn, (-.12, 0), 30), (e.fig, a['windup'][1](.1), (-.95, 1.25), 38)],
                stimmung='wald', el=-2, hoehe=1.62, mitte=1.36, fuell=1.3)
