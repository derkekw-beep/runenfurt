"""Riesenfledermäuse: fünf Tiere stoßen vor dem Mond herab, die vorderste mit aufgerissenem Maul."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('nachtfalter')
    f, a = e.fig, e.anims
    h = (
        Haltung()
        .dreh('huefte', 'x', -38)
        .dreh('huefte', 'y', -8)
        .dreh('kopf', 'x', 34)
        .dreh('kiefer', 'x', 38)
        .dreh('hl1.L', 'x', -20)
        .dreh('hl1.R', 'x', -34)
    )
    schwinge(h, 24, 10, 10, 4)
    k = 1.9
    mond = drehteil([(1.45, 0), (1.45, 0.01)], 48).gedreht('x', 90).verschoben(0.75, 9.5, 4.1)
    return dict(
        gruppe=[
            (f, h, (0.0, 0, 0.52), -22, k),
            (f, a['walk'][1](0.05), (-1.00, 1.6, 1.55), -10, k),
            (f, a['walk'][1](0.40), (1.10, 1.9, 1.35), -44, k),
            (f, a['idle'][1](0.0), (0.12, 3.2, 2.45), -24, k),
            (f, a['walk'][1](0.2), (-1.30, 4.4, 3.05), 18, k),
        ],
        extra=[(mond, S.glut('#8f97a8', '#c4cad6', 0.9, 1.2))],
        stimmung='nacht',
        el=-6,
        hoehe=2.0,
        mitte=1.32,
        fuell=2.0,
        belichtung=1.2,
    )
