"""Fliegender Sarg: Geisterfledermäuse schleppen ihn heran, der Deckel klafft, eine Knochenhand greift heraus."""
from karten import *


def szene():
    e = fig('flugsamen')
    h = Haltung(e.anims['strike'][1](.22))
    return dict(gruppe=[(e.fig, h, (.06, .0, 1.1), -34)], stimmung='nacht', el=8, hoehe=2.35, mitte=1.80, fuell=2.0, belichtung=1.25, saat=11)
