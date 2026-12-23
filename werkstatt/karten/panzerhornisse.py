"""Gargoylefürst: steht mit ausgebreiteten Schwingen und gespreizten Eisenklauen in der Burgruine."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('panzerhornisse')
    h = (
        Haltung()
        .dreh('huefte', 'x', 4)
        .dreh('brust', 'x', 4)
        .dreh('brust', 'z', 10)
        .dreh('kopf', 'x', 8)
        .dreh('kopf', 'z', -8)
        .dreh('kiefer', 'x', 20)
    )
    h.dreh('hl1.L', 'x', 26).dreh('hl1.R', 'x', 34).dreh('hl2.L', 'x', -14).dreh('hl2.R', 'x', -18).dreh('hl1.L', 'y', -14).dreh(
        'hl1.R', 'y', 14
    ).dreh('hl3.L', 'x', -12).dreh('hl3.R', 'x', -16)
    h.dreh('oa.R', 'x', -20).dreh('oa.R', 'y', 34).dreh('ua.R', 'x', -14).dreh('ha.R', 'x', -10).dreh('oa.L', 'y', -26).dreh('oa.L', 'x', -6).dreh(
        'ua.L', 'x', -8
    )
    schwinge(h, 30, 10, 8, 10)
    return dict(gruppe=[(e.fig, h, (0.02, 0, 0.02), -22, 1.60)], stimmung='burg', el=-5, hoehe=2.42, mitte=1.24, fuell=1.3)
