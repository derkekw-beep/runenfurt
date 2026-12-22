"""Hexe: beugt sich über das grüne Licht, hinter ihr steigen ihre Toten aus dem Nebel."""
from karten import *


def szene():
    e = fig('wurzelmutter')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(14, dreh=-14).kopf(-26, dreh=10, neig=-5)
    h.greif('R', (.42, -.52, -.28), (.02, -.06, 1), pol=(1, .4, -.6)).greif('L', (.12, -.72, .02), (.65, .05, .75), pol=(1, .3, -.8)).faust('L', .30, .15)
    k = fig('kiesel')
    a = k.anims
    toten = [(k.fig, a['windup'][1](1.), (-1.05, 1.7), -4), (k.fig, a['walk'][1](.3), (1.10, 2.0), -30), (k.fig, a['idle'][1](.0), (.30, 3.0), -12)]
    return dict(gruppe=[(e.fig, h, (.10, 0), -8)] + toten, stimmung='gift', el=-3, hoehe=1.78, mitte=1.30, fuell=1.3)
