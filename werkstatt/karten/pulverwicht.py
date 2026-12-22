"""Sprenggoblin holt mit der brennenden Bombe über dem Kopf aus."""
from karten import *


def szene():
    e = fig('pulverwicht')
    h = Haltung(e.anims['windup'][1](1)).kopf(6, dreh=14).dreh('kiefer', 'x', 16)
    truemmer = quaderschutt(1.0, 26, 3, .5).skaliert(.8).verschoben(-1.5, 2.2, 0) + quaderschutt(1.0, 26, 4, .6).skaliert(.8).verschoben(1.7, 2.0, 0)
    return dict(gruppe=[(e.fig, h, (.02, 0), -20)], stimmung='glut', el=-2, hoehe=1.46, mitte=1.06, extra=[(truemmer, S.fels('#5a4e44', '#241c18'))], fuell=1.4)
