"""Riese: holt mit beiden Fäusten aus, die gesprengten Ketten fliegen; zu seinen Füßen weicht ein Ritter zurück."""
from karten import *
from figuren.teile_g import *


def szene():
    e, r = fig('steinhueter'), fig('eisenwaechter')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(10, dreh=-22).kopf(-4, dreh=20).bein('L', vor=30, knie=26, seit=13).bein('R', vor=-18, knie=26, seit=14)
    e.fig.stell(h)
    fass_an(e.fig, h, 'R', (-.60, -.06, 1.92), (.3, .75, .6), pol=(1, .2, -.4))
    fass_an(e.fig, h, 'L', (.60, -.46, 1.02), (-.5, -.8, .2), pol=(1, .4, -.4))
    h.extra['zug'] = v3(-.7, .5, .2)
    k = Haltung(r.anims['idle'][1](0)).rumpf(-14, dreh=10).kopf(-22, dreh=-8).bein('L', vor=34, knie=30, seit=9).bein('R', vor=-26, knie=34, seit=9)
    return dict(gruppe=[(e.fig, h, (.06, 0), -14), (r.fig, k, (-.44, -.95, -.16), 158, .56)], stimmung='sonne', el=-5, hoehe=2.16, mitte=1.14, fuell=1.5, belichtung=1.15, team=(.26, .13, .07))
