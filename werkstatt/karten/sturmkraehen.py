"""Gargoyles: einer kauert mit halb geöffneten Schwingen auf der Mauerkrone, zwei kreisen dahinter im Sturm."""

from karten import *
from figuren.teile_h import aufsetzhoehe, schwinge


def szene():
    e = fig('kraehe')
    f, a = e.fig, e.anims
    h = (
        Haltung()
        .dreh('huefte', 'x', 34)
        .dreh('hals1', 'x', -22)
        .dreh('kopf', 'x', -16)
        .dreh('kopf', 'z', 10)
        .dreh('kiefer', 'x', 16)
        .dreh('schwanz1', 'x', -36)
    )
    for q, g in (('L', 1), ('R', -1)):
        h.dreh('oa.' + q, 'x', 4).dreh('oa.' + q, 'y', -g * 12).dreh('ua.' + q, 'x', 26).dreh('hl1.' + q, 'x', -66).dreh(
            'hl1.' + q, 'z', g * 26
        ).dreh('hl2.' + q, 'x', 46).dreh('hl3.' + q, 'x', -14)
    schwinge(h, 20, 8, 6, 20)
    st, dunkel = S.fels('#77736a', '#35322c', 0.35), S.fels('#5c584f', '#2a2722', 0.3)
    mauer_ = [
        (kasten(1.30, 0.80, 0.62, 0.05, (0, 0.10, -0.31)).genarbt(0.012, 6), st),
        (kasten(0.80, 0.74, 0.44, 0.05, (-1.12, 0.16, 0.02)).genarbt(0.012, 6, 2), dunkel),
        (kasten(0.80, 0.74, 0.44, 0.05, (1.16, 0.16, 0.02)).genarbt(0.012, 6, 3), dunkel),
        (kasten(4.0, 0.70, 2.2, 0.05, (0, 0.16, -1.65)).genarbt(0.012, 5, 4), dunkel),
    ]
    k = 1.45
    mauer_ = [(n.verschoben(0, 0, 1.70), s) for n, s in mauer_]
    return dict(
        gruppe=[
            (f, h, (0.02, -0.06, aufsetzhoehe(f, h, 1.69, k)), -24, k),
            (f, a['walk'][1](0.05), (-0.80, 3.0, 3.30), 22, k),
            (f, a['walk'][1](0.40), (0.98, 4.0, 3.55), -44, k),
        ],
        extra=mauer_,
        stimmung='sturm',
        el=-4,
        hoehe=1.85,
        mitte=2.30,
        fuell=1.2,
    )
