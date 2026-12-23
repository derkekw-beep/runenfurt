"""Sturmkanone: die Spulen sind geladen, zwischen den Fanghörnern steht der Lichtbogen, der Lenker hat die Hand am Hebel."""
from karten import *


def szene():
    e = fig('gewitterkarren')
    return dict(gruppe=[(e.fig, e.anims['windup'][1](1.), (.20, .60), -26)], stimmung='nacht', el=12, hoehe=2.32, mitte=1.10, fuell=1.5, saat=15)
