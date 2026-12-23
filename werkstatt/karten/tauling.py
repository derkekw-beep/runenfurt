"""Seelenlicht: trägt sein Licht zwischen den Gräbern hindurch."""
from karten import *


def szene():
    e = fig('tauling')
    h = Haltung(e.anims['idle'][1](.2)).dreh('brust', 'x', -4).dreh('kopf', 'x', -4).dreh('kopf', 'y', 6)
    h.extra.update(licht=1.25, wind=.03)
    return dict(gruppe=[(e.fig, h, (0, 0), 20)], stimmung='gruft', el=-2, hoehe=1.72, mitte=.88, fuell=1.0)
