"""Lanzenreiter: Ansturm im Morgenlicht, dahinter die nächste Reihe."""
from karten import *


def szene():
    e = fig('hornbulle')
    lauf = e.anims['run'][1]
    held = lauf(.62)
    ross, reiter = held.glied
    ross.dreh('hals1', 'z', 12).dreh('hals1', 'x', -14).dreh('kopf', 'x', 6)
    reiter.rumpf(12, dreh=10).kopf(-4, dreh=-2).greif('R', (.16, -.30, -.40), (.035, -1, -.10), 'welt', (1, .6, -.1))
    return dict(gruppe=[(e.fig, held, (.34, .3), -5), (e.fig, lauf(.15), (-1.5, 4.0), -4), (e.fig, lauf(.85), (2.2, 4.6), -6)], stimmung='sonne', el=-2, hoehe=2.75, mitte=1.45, fuell=1.2)
