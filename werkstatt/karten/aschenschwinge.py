"""Lavadrache: gewaltig, aus der Untersicht, über erkalteten Lavafeldern; Haupt und Joch ragen ins Bild."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('aschenschwinge')
    h = (
        Haltung()
        .dreh('huefte', 'x', -20)
        .dreh('hals1', 'x', 4)
        .dreh('hals1', 'z', -8)
        .dreh('hals2', 'x', 10)
        .dreh('hals2', 'z', -8)
        .dreh('kopf', 'x', 10)
        .dreh('kopf', 'z', -8)
        .dreh('kiefer', 'x', 28)
        .dreh('vl1.L', 'x', -16)
        .dreh('vl1.R', 'x', -36)
        .dreh('vl2.R', 'x', -14)
        .dreh('schwanz2', 'z', 20)
        .dreh('schwanz3', 'z', 22)
    )
    schwinge(h, 30, 10, 10, 4)
    return dict(gruppe=[(e.fig, h, (-0.12, 0, 0.10), 36, 1.35)], stimmung='glut', el=-7, hoehe=2.85, mitte=1.62, fuell=1.2)
