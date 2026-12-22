"""Goblin-Oger holt mit dem Baumstamm aus, im Korb feuern ihn die Speergoblins an."""
from karten import *


def szene():
    e = fig('astriese')
    oger, eins, zwei = e.anims['idle'][1](0).glied
    h = Haltung(oger).rumpf(26, dreh=-10).kopf(-30, dreh=8).dreh('kiefer', 'x', 18).greif('R', (.36, -.34, .12), (.06, .10, 1), pol=(1, .4, -.4)).arm('L', vor=34, seit=30, beuge=70).faust('L', .55, .4)
    return dict(gruppe=[(e.fig, Gemeinsam(h, eins, Haltung(zwei).kopf(-20, dreh=-20)), (.18, 0), -16)], stimmung='sturm', el=-5, hoehe=3.75, mitte=2.25, fuell=5.)
