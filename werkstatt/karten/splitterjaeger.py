"""Alter Jäger: Trichterbüchse aus der Hüfte auf den Betrachter gerichtet."""
from karten import *


def szene():
    e = fig('splitterjaeger')
    return dict(gruppe=[(e.fig, e.anims['windup'][1](1), (-.10, 0), 26)], stimmung='frost', el=-3, hoehe=1.75, mitte=1.22, fuell=1.6)
