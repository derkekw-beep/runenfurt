"""Knochendrachen: zwei Gerippe über dem Gräberfeld, das vordere reißt den Schädel auf."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('jungrochen')
    h = (
        Haltung()
        .dreh('huefte', 'x', -26)
        .dreh('huefte', 'y', 5)
        .dreh('hals1', 'x', -4)
        .dreh('hals1', 'z', 14)
        .dreh('hals2', 'x', 4)
        .dreh('hals2', 'z', 12)
        .dreh('hals3', 'x', 14)
        .dreh('kopf', 'x', 14)
        .dreh('kopf', 'z', -10)
        .dreh('kiefer', 'x', 34)
    )
    h.dreh('schwanz1', 'z', -14).dreh('schwanz2', 'z', -22).dreh('schwanz3', 'z', -24).dreh('vl1.L', 'x', -30).dreh('vl1.R', 'x', -10)
    schwinge(h, 30, 14, 12, 4)
    return dict(
        gruppe=[(e.fig, h, (0.16, 0, 0.55), -40, 1.4), (e.fig, e.anims['walk'][1](0.05), (-1.15, 5.6, 1.75), 6, 1.4)],
        stimmung='gruft',
        el=-4,
        hoehe=2.35,
        mitte=1.52,
        fuell=1.3,
    )
