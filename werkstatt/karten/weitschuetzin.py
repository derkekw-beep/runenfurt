"""Scharfschützin: kniet hinter der aufgelegten Luntenbüchse im kahlen Wald, die Lunte glimmt."""
from karten import *


def szene():
    e = fig('weitschuetzin')
    return dict(gruppe=[(e.fig, e.anims['windup'][1](1), (-.28, .10), 38)], stimmung='nacht', el=2, hoehe=1.62, mitte=.80, fuell=1.7)
