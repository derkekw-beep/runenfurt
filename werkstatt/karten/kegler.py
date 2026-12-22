"""Felsentroll: stemmt die Felskugel über den Kopf, bevor er sie die Furt hinunterkegelt."""
from karten import *
from figuren.teile_g import *


def szene():
    e = fig('kegler')
    f = e.fig
    h = Haltung(e.anims['idle'][1](0)).rumpf(16, dreh=-10).kopf(-20, dreh=22).bein('L', vor=34, knie=36, seit=14).bein('R', vor=-14, knie=30, seit=16)
    h.extra.update(kx=.0, ky=.04, kz=2.10, rolle=30, kugel=1)
    f.stell(h)
    fass_an(f, h, 'R', (-.33, .02, 1.96), (0, -.7, .7), pol=(1, -.2, -.3))
    fass_an(f, h, 'L', (.33, .02, 1.96), (0, -.7, .7), pol=(1, -.2, -.3))
    return dict(gruppe=[(f, h, (0, 0), -18)], stimmung='wald', el=-5, hoehe=2.04, mitte=1.44, fuell=2.8, belichtung=1.35, team=(.26, .13, .07))
