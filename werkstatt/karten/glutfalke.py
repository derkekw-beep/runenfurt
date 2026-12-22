"""Phönix: steigt mit weit geschlagenen Schwingen aus Asche und Glut auf, die Fänge vorgestreckt."""

from karten import *
from figuren.teile_h import schwinge


def szene():
    e = fig('glutfalke')
    h = (
        Haltung()
        .dreh('huefte', 'x', -48)
        .dreh('hals1', 'x', 16)
        .dreh('hals1', 'z', -14)
        .dreh('kopf', 'x', 30)
        .dreh('kopf', 'z', -34)
        .dreh('kiefer', 'x', 26)
        .dreh('hl1.L', 'x', -34)
        .dreh('hl1.R', 'x', -10)
        .dreh('hl2.L', 'x', -34)
        .dreh('hl2.R', 'x', -20)
        .dreh('schwanz1', 'x', -8)
        .dreh('schwanz2', 'z', 14)
        .dreh('schwanz3', 'z', 14)
    )
    schwinge(h, 22, 10, 10, 4, zurueck=-22)
    rg = np.random.default_rng(2)
    asche = [
        (
            summe(
                [
                    stein((r, r, r * 0.6), i, 0.8, 8).verschoben(x, y, z)
                    for i, (x, y, z, r) in enumerate(
                        zip(rg.normal(0, 0.55, 40), rg.normal(0.1, 0.5, 40), rg.uniform(0.02, 0.16, 40), rg.uniform(0.02, 0.06, 40))
                    )
                ]
            ),
            S.glut('#c82a02', '#ff8c28', 2.4, 9.0),
        ),
        (steine((0, 0.2), 0.9, 40, (0.06, 0.22), 4, 0.25), S.fels('#3a3532', '#141110')),
    ]
    return dict(gruppe=[(e.fig, h, (0.0, 0, 0.62), -20, 1.5)], extra=asche, stimmung='sonne', el=-4, hoehe=2.30, mitte=1.50, fuell=1.2, dunst=1.1)
