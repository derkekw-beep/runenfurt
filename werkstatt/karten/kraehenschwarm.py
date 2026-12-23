"""Gargoyleschwarm: sechs Steinbestien stürzen sich aus dem Nachthimmel, die vorderste speit Feuer."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('kraehe')
    f, a = e.fig, e.anims
    h = (
        Haltung()
        .dreh('huefte', 'x', 22)
        .dreh('hals1', 'x', -6)
        .dreh('kopf', 'x', -10)
        .dreh('kiefer', 'x', 36)
        .dreh('hl1.L', 'x', 30)
        .dreh('hl1.R', 'x', 52)
        .dreh('schwanz1', 'x', 10)
    )
    for q, g in (('L', 1), ('R', -1)):
        h.dreh('oa.' + q, 'x', -30).dreh('oa.' + q, 'y', -g * 34).dreh('ua.' + q, 'x', -20)
    schwinge(h, 26, 10, 10, 0)
    h.extra['feuer'] = 0.95
    k = 1.5
    return dict(
        gruppe=[
            (f, h, (0.04, 0, 0.62), -26, k),
            (f, a['walk'][1](0.0), (-0.86, 1.9, 1.75), -14, k),
            (f, a['walk'][1](0.35), (1.05, 2.4, 1.55), -40, k),
            (f, a['windup'][1](1), (0.22, 3.4, 2.75), -20, k),
            (f, a['walk'][1](0.6), (-1.10, 5.0, 3.35), -8, k),
            (f, a['walk'][1](0.15), (1.75, 5.4, 3.25), -36, k),
        ],
        stimmung='nacht',
        el=-8,
        hoehe=2.25,
        mitte=1.50,
        fuell=1.35,
    )
