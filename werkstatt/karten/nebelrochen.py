"""Jungdrache: bäumt sich im Flug auf, der Hals gespannt, Feuer schlägt aus dem Rachen."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('rochen')
    h = (
        Haltung()
        .dreh('huefte', 'x', -30)
        .dreh('huefte', 'y', -6)
        .dreh('hals1', 'x', 6)
        .dreh('hals1', 'z', -14)
        .dreh('hals2', 'x', 10)
        .dreh('hals2', 'z', -8)
        .dreh('kopf', 'x', 16)
        .dreh('kopf', 'z', -8)
        .dreh('kiefer', 'x', 34)
    )
    h.dreh('vl1.L', 'x', -26).dreh('vl1.R', 'x', -46).dreh('vl2.R', 'x', -16).dreh('schwanz1', 'x', 10).dreh('schwanz2', 'z', 22).dreh(
        'schwanz3', 'z', 24
    )
    schwinge(h, 66, 16, 14, 2)
    h.extra['feuer'] = 0.85
    return dict(gruppe=[(e.fig, h, (-0.10, 0, 0.50), 48, 1.28)], stimmung='wald', el=-4, hoehe=2.40, mitte=1.45, fuell=1.35)
