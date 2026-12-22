"""Höllendrache: aufgerichtet, die Glut hinter den Bauchschienen lodert, der Rachen steht offen."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('laternenfisch')
    h = (
        Haltung()
        .dreh('huefte', 'x', 2)
        .dreh('hals1', 'x', 4)
        .dreh('hals1', 'z', 8)
        .dreh('hals2', 'x', 8)
        .dreh('hals2', 'z', 8)
        .dreh('kopf', 'x', 4)
        .dreh('kopf', 'z', 8)
        .dreh('kiefer', 'x', 32)
        .dreh('schwanz2', 'z', 24)
        .dreh('schwanz3', 'z', 26)
        .dreh('hl1.L', 'x', -14)
        .dreh('hl1.R', 'x', 14)
    )
    schwinge(h, 12, 8, 8, 10, zurueck=-6)
    return dict(gruppe=[(e.fig, h, (0.10, 0, 0.40), -30, 1.45)], stimmung='nacht', el=-5, hoehe=2.15, mitte=1.30, fuell=2.1, belichtung=1.3)
