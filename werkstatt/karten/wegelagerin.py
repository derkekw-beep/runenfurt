"""Assassine: im Ausfall aus der Nacht, eine Klinge erhoben, die andere vor dem Leib."""
from karten import *


def szene():
    e = fig('wegelagerin')
    h = Haltung(e.anims['windup'][1](1)).rumpf(16, dreh=-16).kopf(-14, dreh=14)
    h.greif('R', (.58, -.30, .38), (-.62, -.10, .78), pol=(1, .3, .2)).greif('L', (.16, -.66, -.22), (.70, -.20, .75), pol=(1, .3, -.3))
    h.extra['wind'] = .3
    return dict(gruppe=[(e.fig, h, (.05, 0), 16)], stimmung='nacht', el=-2, hoehe=1.72, mitte=1.02, fuell=1.6)
