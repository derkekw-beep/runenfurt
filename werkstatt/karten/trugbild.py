"""Trugbild: ein Ritter holt aus, und aus ihm treten zwei bleiche Abbilder mit demselben Hieb, die im Nebel zerfasern."""
from karten import *
from figuren.teile_zauber2 import *


def szene():
    e = fig('eisenwaechter')
    h = Haltung(e.anims['windup'][1](1)).rumpf(4, dreh=-16, neig=-4).kopf(2, dreh=10)
    h.greif('R', (.34, .02, .80), (.30, .42, .85)).bein('L', vor=36, knie=44, seit=10).bein('R', vor=-24, knie=16, seit=12, ein=-16)
    ab1 = trug(fig('eisenwaechter').fig, erscheinung('#ddd2ea', '#6a5f86', .86, (1., .1, 0.), -.25, .35, 1, 1.0, .25))
    ab2 = trug(fig('eisenwaechter').fig, erscheinung('#cfc4e2', '#7a7096', .66, (1., .1, 0.), .35, 1.05, 2, 1.0, .30))
    nebel = dunst([(-1.3, 1.6, .15, .7), (-.3, 1.3, .05, .6), (.7, 1.1, .1, .65), (1.6, 1.8, .2, .8), (.4, 2.6, .5, 1.0)], '#d6cce0', 1.5, 1.4, .6, .9, 4)
    gruppe = [(e.fig, h, (-.30, -.25), 2), (ab1, h, (.42, .75), 2), (ab2, h, (1.14, 1.85), 2)]
    return dict(gruppe=gruppe, stimmung='spiegel', el=1, hoehe=2.95, mitte=1.26, extra=[himmel('spiegel', (.7, .6), .4, 3), nebel], fuell=1.2, dunst=.5)
