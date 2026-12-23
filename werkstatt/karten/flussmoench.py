"""Kampfmönch: steht ruhig in der Deckung, die gebundenen Fäuste erhoben, der Blick fest."""
from karten import *
from figuren.teile_i import setze, v3


def szene():
    e = fig('flussmoench')
    f = e.fig.h / 1.8
    h = Haltung(e.anims['idle'][1](.2)).rumpf(4, dreh=-22).kopf(6, dreh=26)
    setze(e.fig, h, 'R', v3(-.20, -.42, 1.40) * f, (-.25, -.35, .9), (1, .2, -.8))
    setze(e.fig, h, 'L', v3(.14, -.58, 1.20) * f, (-.35, .25, .9), (1, .1, -.8))
    return dict(gruppe=[(e.fig, h, (.04, 0), 14)], stimmung='sonne', el=1, hoehe=1.62, mitte=1.18, fuell=1.4, saat=11)
