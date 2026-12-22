"""Kanonenriese: legt das Rohr an und visiert, die Lunte glimmt schon am Zündloch."""
from karten import *
from figuren.teile_g import *


def szene():
    e = fig('brockenwerfer')
    h = e.anims['windup'][1](1)
    rg = np.random.default_rng(5)
    funken = summe(stein(rg.uniform(.006, .015), i, 0, 6).verschoben(.34 + rg.normal() * .07, .30 + rg.normal() * .06, 1.84 + abs(rg.normal()) * .15) for i in range(26))
    return dict(gruppe=[(e.fig, h, (.16, 0), -28)], extra=[(funken, S.glut('#ff7a1c', '#ffe0a0', 7.))], stimmung='burg', el=-3, hoehe=2.0, mitte=1.26, fuell=1.6, belichtung=1.2)
