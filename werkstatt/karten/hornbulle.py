"""Lanzenreiter: Ansturm im Morgenlicht, dahinter die nächste Reihe."""
from karten import *


def szene():
    e = fig('hornbulle')
    lauf = e.anims['run'][1]
    held = lauf(.62)
    ross, reiter = held.glied
    ross.dreh('hals1', 'z', 8).dreh('hals1', 'x', -14).dreh('kopf', 'x', 6)
    reiter.rumpf(12, dreh=10).kopf(-4, dreh=-2).greif('R', (.16, -.30, -.40), (-.105, -1, -.02), 'welt', (1, .6, -.1))
    return dict(gruppe=[(e.fig, held, (.42, .2), -15), (e.fig, lauf(.15), (-1.3, 4.4), -15), (e.fig, lauf(.85), (2.3, 4.6), -15)], stimmung='sonne', el=-2, hoehe=2.70, mitte=1.52, fuell=1.2)
