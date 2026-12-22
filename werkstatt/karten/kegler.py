"""Felsentroll: stemmt die Felskugel über den Kopf, bevor er sie die Furt hinunterkegelt."""
from karten import *
from figuren.teile_g import *


def szene():
    e = fig('kegler')
    f = e.fig
    h = Haltung(e.anims['idle'][1](0)).rumpf(16, dreh=-10).kopf(-24, dreh=10).bein('L', vor=34, knie=36, seit=14).bein('R', vor=-14, knie=30, seit=16)
    h.extra.update(kx=.0, ky=-.30, kz=1.98, rolle=30, kugel=1)
    f.stell(h)
    fass_an(f, h, 'R', (-.33, -.30, 1.86), (0, -.7, .7), pol=(1, -.2, -.3))
    fass_an(f, h, 'L', (.33, -.30, 1.86), (0, -.7, .7), pol=(1, -.2, -.3))
    return dict(gruppe=[(f, h, (0, 0), -18)], stimmung='wald', el=-5, hoehe=2.10, mitte=1.36, fuell=1.7, belichtung=1.3, team=(.26, .13, .07))
