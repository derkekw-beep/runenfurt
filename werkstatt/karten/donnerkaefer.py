"""Bombenballon: treibt über das Schlachtfeld, der Skelettlenker holt aus, um die große Bombe loszuschneiden."""

from karten import *


def szene():
    e = fig('donnerkaefer')
    h = e.anims['windup'][1](1.0)
    h.glied[0].dreh('huelle', 'y', 5).dreh('korb', 'y', -9)
    h.glied[1].kopf(2, dreh=8)
    return dict(gruppe=[(e.fig, h, (-0.06, 0, 1.0), 6, 1.0)], stimmung='sturm', el=-5, hoehe=2.72, mitte=2.32, fuell=1.4)
