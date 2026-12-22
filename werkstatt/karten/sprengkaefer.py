"""Sprengskelette: zwei rennen mit brennenden Fässern auf den Betrachter zu."""
from karten import *


def szene():
    e = fig('sprengkaefer')
    vorn = Haltung(e.anims['walk'][1](.22)).rumpf(10, neig=-8, dreh=10).kopf(-14, neig=10, dreh=-6).dreh('kiefer', 'x', 10)
    vorn.extra['kipp'] = 4
    zweit = Haltung(e.anims['walk'][1](.72)).rumpf(6, neig=8).kopf(-10, neig=-8, dreh=6)
    return dict(gruppe=[(e.fig, vorn, (-.06, -.05), 20), (e.fig, zweit, (.66, 1.55), 4)], stimmung='sonne', el=3, hoehe=1.60, mitte=.84, fuell=1.6, belichtung=1.1, saat=6)
