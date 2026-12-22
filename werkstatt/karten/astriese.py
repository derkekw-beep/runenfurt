"""Goblin-Oger holt mit dem Baumstamm aus, im Korb feuern ihn die Speergoblins an."""
from karten import *


def szene():
    e = fig('astriese')
    oger, eins, zwei = e.anims['idle'][1](0).glied
    h = Haltung(oger).rumpf(30, dreh=-10, neig=-9).kopf(-34, dreh=8, neig=6).dreh('kiefer', 'x', 18).greif('R', (.36, -.34, .12), (-.22, .10, 1), pol=(1, .4, -.4)).arm('L', vor=34, seit=30, beuge=70).faust('L', .55, .4)
    return dict(gruppe=[(e.fig, Gemeinsam(h, eins, Haltung(zwei).kopf(-20, dreh=-20)), (.30, 0), -30)], stimmung='sturm', el=3, hoehe=3.75, mitte=2.16, fuell=2.)
