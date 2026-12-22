"""Blitzkobolde: drei Mann hoch, die Spulen knistern."""
from karten import *


def szene():
    e = fig('zitterling')
    a = e.anims
    vorn = Haltung(a['idle'][1](.0)).rumpf(18, dreh=10).kopf(-26, dreh=-6)
    vorn.greif('R', (.30, -.52, -.40), (.12, .06, 1), pol=(.8, .9, -.4)).greif('L', (.12, -.62, -.10), (.4, -.3, .85), pol=(.9, .4, -.8)).faust('L', .30, .2)
    vorn.extra.update(blitz=1.6)
    return dict(gruppe=[(e.fig, vorn, (.02, 0), -14), (e.fig, a['windup'][1](1.), (-.66, 1.25), 14), (e.fig, a['strike'][1](.4), (.70, 1.2), -30)], stimmung='sturm', el=3, hoehe=1.78, mitte=.92, fuell=1.25)
