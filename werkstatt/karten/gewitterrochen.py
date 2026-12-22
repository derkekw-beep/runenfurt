"""Sturmdrache: windet sich durch die Gewitterwolken, Blitze springen über den Rücken und aus dem Maul."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('gewitterrochen')
    h = (
        Haltung()
        .dreh('huefte', 'x', -24)
        .dreh('hals1', 'x', -10)
        .dreh('hals1', 'z', -16)
        .dreh('hals2', 'x', -6)
        .dreh('hals2', 'z', -14)
        .dreh('hals3', 'x', 26)
        .dreh('hals3', 'z', 16)
        .dreh('kopf', 'x', 18)
        .dreh('kopf', 'z', 12)
        .dreh('kiefer', 'x', 28)
        .dreh('schwanz1', 'x', 10)
        .dreh('schwanz1', 'z', 20)
        .dreh('schwanz2', 'z', 30)
        .dreh('schwanz2', 'x', 14)
        .dreh('schwanz3', 'z', 34)
        .dreh('schwanz3', 'x', 16)
        .dreh('schwanz4', 'z', 30)
    )
    schwinge(h, 26, 12, 12, 10)
    h.extra.update(sturm=1.0, feuer=0.8)
    return dict(gruppe=[(e.fig, h, (-0.14, 0, 0.55), 34, 1.4)], stimmung='sturm', el=-4, hoehe=2.25, mitte=1.70, fuell=2.2, glanz=1.7, belichtung=1.3)
