"""Elfenschützin: aufrecht im vollen Auszug, kaltes Mondlicht auf der blassen Rüstung."""
from karten import *


def szene():
    e = fig('sternschuetzin')
    return dict(gruppe=[(e.fig, e.anims['windup'][1](1), (-.10, 0), 34)], stimmung='nacht', el=-3, hoehe=1.75, mitte=1.42, fuell=1.15)
