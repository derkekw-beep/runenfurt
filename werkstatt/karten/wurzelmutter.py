"""Hexe: beugt sich über das grüne Licht, hinter ihr steigen ihre Toten aus dem Nebel."""
from karten import *


def szene():
    e = fig('wurzelmutter')
    h = Haltung(e.anims['idle'][1](.2)).rumpf(14, dreh=-14).kopf(-26, dreh=10, neig=-5)
    h.greif('R', (.42, -.40, -.72), (.10, -.10, 1), pol=(.6, .6, -1)).greif('L', (.12, -.72, .02), (.65, .05, .75), pol=(1, .3, -.8)).faust('L', .30, .15)
    k = fig('kiesel')
    a = k.anims
    toten = [(k.fig, a['windup'][1](1.), (-.80, 1.1), 6), (k.fig, a['walk'][1](.3), (.88, .9), -34), (k.fig, a['idle'][1](.0), (.55, 2.6), -12)]
    return dict(gruppe=[(e.fig, h, (.10, 0), -8)] + toten, stimmung='gift', el=-3, hoehe=1.84, mitte=1.26, fuell=1.3)
